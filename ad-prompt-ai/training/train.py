"""Local completion-only QLoRA training for the studio's Qwen3 4B base."""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "deps"))
import torch
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer


def dataset(file, tokenizer, max_tokens):
    result = []
    for index, line in enumerate(file.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        answer = row["completion"][0]["content"]
        json.loads(answer)
        prefix = tokenizer.apply_chat_template(
            row["prompt"], tokenize=True, add_generation_prompt=True, enable_thinking=False
        )
        target = tokenizer.encode(answer, add_special_tokens=False) + [tokenizer.eos_token_id]
        if len(prefix) + len(target) > max_tokens:
            print(f"Skipping {file.name}:{index}, {len(prefix) + len(target)} tokens exceeds {max_tokens}.", flush=True)
            continue
        result.append((prefix + target, len(prefix)))
    if not result:
        raise RuntimeError(f"No usable rows in {file.name}")
    return result


def row_loss(model, row):
    ids, prefix = row
    tokens = torch.tensor([ids], device="cuda", dtype=torch.long)
    positions = torch.arange(prefix - 1, tokens.shape[1] - 1, device="cuda")
    response = model(input_ids=tokens, use_cache=False, logits_to_keep=positions)
    return torch.nn.functional.cross_entropy(response.logits[0].float(), tokens[0, prefix:]), len(positions)


@torch.no_grad()
def evaluate(model, examples):
    model.eval()
    summed = 0
    count = 0
    for row in examples:
        loss, tokens = row_loss(model, row)
        summed += loss.item() * tokens
        count += tokens
    return summed / count


def train(opts):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA training requires the local NVIDIA GPU.")
    torch.manual_seed(7241)
    randomizer = random.Random(7241)
    gpu = torch.cuda.get_device_properties(0)
    print(f"Training on {gpu.name} ({gpu.total_memory / 1024**3:.1f} GiB VRAM)", flush=True)
    checkpoint = HERE / "hf-qwen3-4b"
    tokenizer = AutoTokenizer.from_pretrained(checkpoint, local_files_only=True)
    train_rows = dataset(opts.data / "train.jsonl", tokenizer, opts.max_tokens)
    holdout = dataset(opts.data / "eval.jsonl", tokenizer, opts.max_tokens)
    if opts.focus_long:
        long_rows = [row for row in train_rows if len(row[0]) > opts.focus_long]
        anchors = [row for row in train_rows if len(row[0]) <= opts.focus_long]
        if not long_rows:
            raise RuntimeError("No longer samples fit the follow-up context window.")
        train_rows = long_rows + randomizer.sample(anchors, min(24, len(anchors)))
        print(f"Follow-up includes {len(long_rows)} longer rows and {len(train_rows) - len(long_rows)} anchor rows.", flush=True)
    if opts.limit:
        train_rows = train_rows[:opts.limit]
    print(f"Using {len(train_rows)} training and {len(holdout)} held-out rows.", flush=True)
    base = AutoModelForCausalLM.from_pretrained(
        checkpoint, torch_dtype=torch.bfloat16, local_files_only=True,
        device_map={"": 0}, attn_implementation="sdpa",
    )
    if not getattr(base, "is_loaded_in_4bit", False):
        raise RuntimeError("Expected a 4-bit checkpoint.")
    base.requires_grad_(False)
    base.config.use_cache = False
    base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    base.enable_input_require_grads()
    if opts.resume:
        model = PeftModel.from_pretrained(base, opts.resume, is_trainable=True)
    else:
        model = get_peft_model(base, LoraConfig(
            r=opts.rank, lora_alpha=opts.rank * 2, lora_dropout=0.04,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
            task_type="CAUSAL_LM", bias="none",
        ))
    model.print_trainable_parameters()
    parameters = [parameter for parameter in model.parameters() if parameter.requires_grad]
    optimizer = torch.optim.AdamW(parameters, lr=opts.lr, weight_decay=0.01)
    groups_per_epoch = math.ceil(len(train_rows) / opts.accumulate)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=max(1, groups_per_epoch * opts.epochs), eta_min=opts.lr * 0.2
    )
    if opts.resume:
        baseline = evaluate(model, holdout)
        print(f"Resumed adapter held-out completion loss: {baseline:.4f}", flush=True)
    else:
        with model.disable_adapter():
            baseline = evaluate(model, holdout)
        print(f"Base held-out completion loss: {baseline:.4f}", flush=True)
    opts.output.mkdir(parents=True, exist_ok=True)
    metrics = {"resumed_holdout_loss" if opts.resume else "base_holdout_loss": baseline,
               "train_rows": len(train_rows), "holdout_rows": len(holdout),
               "learning_rate": opts.lr, "rank": opts.rank, "epochs": []}
    best = math.inf
    start = time.monotonic()
    for epoch in range(1, opts.epochs + 1):
        model.train()
        randomizer.shuffle(train_rows)
        running = 0
        for start_index in range(0, len(train_rows), opts.accumulate):
            group = train_rows[start_index:start_index + opts.accumulate]
            optimizer.zero_grad(set_to_none=True)
            for row in group:
                loss, _ = row_loss(model, row)
                if not torch.isfinite(loss):
                    raise RuntimeError("Training loss became non-finite.")
                (loss / len(group)).backward()
                running += loss.detach().item()
            torch.nn.utils.clip_grad_norm_(parameters, 1.0)
            optimizer.step()
            scheduler.step()
            done = start_index + len(group)
            if opts.data.name in ("director-data", "craft-data", "original-data") and (done % 12 == 0 or done == len(train_rows)):
                model.save_pretrained(opts.output / "progress", safe_serialization=True)
            if done % (opts.accumulate * 3) == 0 or done == len(train_rows):
                elapsed = time.monotonic() - start
                peak = torch.cuda.max_memory_allocated() / 1024**3
                print(f"Epoch {epoch}/{opts.epochs}, {done}/{len(train_rows)} rows, loss {running/done:.4f}, "
                      f"GPU peak {peak:.2f} GiB, elapsed {elapsed:.1f}s", flush=True)
        val_loss = evaluate(model, holdout)
        result = {"epoch":epoch, "train_loss":running / len(train_rows), "holdout_loss":val_loss}
        print(json.dumps(result), flush=True)
        metrics["epochs"].append(result)
        if val_loss < best:
            best = val_loss
            model.save_pretrained(opts.output / "adapter", safe_serialization=True)
            metrics["best_epoch"] = epoch
        (opts.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Best adapter saved to {opts.output / 'adapter'}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--epochs", type=int, default=2)
    cli.add_argument("--data", type=Path, default=HERE)
    cli.add_argument("--lr", type=float, default=8e-5)
    cli.add_argument("--rank", type=int, default=8)
    cli.add_argument("--max-tokens", type=int, default=1152)
    cli.add_argument("--accumulate", type=int, default=4)
    cli.add_argument("--limit", type=int)
    cli.add_argument("--focus-long", type=int)
    cli.add_argument("--resume", type=Path)
    cli.add_argument("--output", type=Path, default=HERE / "run-01")
    train(cli.parse_args())
