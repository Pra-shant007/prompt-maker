# V7.1 Ad Prompt Studio

V7.1 turns a short ring description into a timed, 15-second vertical commercial treatment in JSON. It uses a local 4-bit Qwen3-4B base with a rank-96 LoRA adapter. The original V7 adapter used rank 64.

**A fresh clone cannot generate prompts on its own.** The base weights, private adapters, training logs and installed Python libraries stay on the training PC. The Windows menu opens files that already exist locally.

Golden-100, Ring-450, their builders, product media and generated samples remain private. This repository contains the training and generation code, Windows dashboard, launchers and guide.

## Local workspace

### V7.1 ring fine-tuning

The Ring-450 run continues from V7 epoch 2 at rank 96 with 198,180,864 trainable parameters. It uses the full 360/45/45 split, a 2,048-token training cap and a 2,048-token generation cap. The original V7 run is separate.

Use option 8 in Open V7.cmd or launch Live V7.1.cmd to open the dashboard. Closing it leaves training running. Option 9 opens the run directory. Check metrics.json for the current status, best epoch by validation loss and final test loss. The completed run selected epoch 2 with validation loss 0.4256 and test loss 0.4332.

The generation command below automatically selects the completed ring-71 run when its status is trained. Until then it defaults to V7. Wait for the training and review processes to exit before using the GPU for another model. To select V7 explicitly, append `--run D:/Ad-Prompt-Studio-V7/gold-01`.

After training the local reviewer runs three sample briefs and stores the raw model text and timing checks under `D:/Ad-Prompt-Studio-V7/ring-71/review`. Check the actual outputs for visual storytelling and product accuracy. Word count and loss alone cannot measure those qualities.

Double-click Open V7.cmd to find the dataset, training log, model or product references.

- Product contains the original ring photo and reference video.
- ad-prompt-ai/training/v7 contains the Golden-100 dataset, its source, training code, generation code and logs.
- ad-prompt-ai/training contains shared train.py, deps and the local Qwen3 base. Keep these together.
- D:\Ad-Prompt-Studio-V7\gold-01 contains the trained adapters and metrics. Epoch 2 had the lowest validation loss.

## Generate from a text brief in PowerShell

Run from this folder with a CUDA-enabled Python environment containing PyTorch, Transformers, PEFT, Accelerate and bitsandbytes. V7.1 reads the system message from its private metrics file. The original V7 fallback reads it from `ad-prompt-ai/training/v7/Golden-100/train.jsonl`. Use `--run` to point to another local directory containing `metrics.json` and the selected epoch folder. Change `--seed` to sample another concept for the same brief.

```powershell
$py = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
if (-not (Test-Path -LiteralPath $py)) { $py = 'python' }
& $py -B -X utf8 ad-prompt-ai/training/v7/generate_v7.py "Rose gold ring with a round diamond, six prongs and pave shoulders"
```

The generator reads a text description. It does not analyze the photo or render video.
