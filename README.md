# V7 Ad Prompt Studio

V7 turns a short product description into a timed, 15-second vertical commercial treatment in JSON. It uses a local 4-bit Qwen3-4B base with a rank-64 LoRA adapter.

**A fresh clone cannot generate prompts on its own.** The base weights, private adapters, training logs and installed Python libraries stay on the training PC. The Windows menu opens files that already exist locally.

The Golden-100 dataset, its builder and the product photo and video are private. This repository contains the training and generation code, launcher and guide.

## Local workspace

Double-click Open V7.cmd to find the dataset, training log, model or product references.

- Product contains the original ring photo and reference video.
- ad-prompt-ai/training/v7 contains the Golden-100 dataset, its source, training code, generation code and logs.
- ad-prompt-ai/training contains shared train.py, deps and the local Qwen3 base. Keep these together.
- D:\Ad-Prompt-Studio-V7\gold-01 contains the trained adapters and metrics. Epoch 2 had the lowest validation loss.

## Generate from a text brief in PowerShell

Run from this folder with a CUDA-enabled Python environment containing PyTorch, Transformers, PEFT, Accelerate and bitsandbytes. The generator reads the system message from `ad-prompt-ai/training/v7/Golden-100/train.jsonl`. Use `--run` to point to another local directory containing `metrics.json` and the selected epoch folder.

```powershell
$py = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
if (-not (Test-Path -LiteralPath $py)) { $py = 'python' }
& $py -B -X utf8 ad-prompt-ai/training/v7/generate_v7.py "Rose gold ring with a round diamond, six prongs and pave shoulders"
```

The generator reads a text description. It does not analyze the photo or render video.
