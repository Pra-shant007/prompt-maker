# Prompt Maker

A local Windows project for turning product briefs into 15-second vertical commercials. It generates text prompts for video models. The V6 workflow combines a learned scene planner, a fine-tuned shot writer and Python rules for timing and continuity.

## Explore examples

- [Rose gold ring in a desert canyon](ad-prompt-ai/training/v5/director-v6/cinema/712/prompt.txt)
- [Rose gold ring in a flooded palace](ad-prompt-ai/training/v5/director-v6/cinema/816/prompt.txt)
- [Perfume in an empty theater](ad-prompt-ai/training/v5/director-v6/cinema/503/prompt.txt)

## Running locally

On the configured training PC, open **V6 Prompt Studio.cmd** and enter an English product description. Add “stationary” for a fixed product. The launcher also accepts the arguments `story` and `classic` for earlier workflows.

This repository is a source snapshot. A fresh clone requires a local Python environment with CUDA PyTorch, Transformers, PEFT, Accelerate, bitsandbytes and safetensors. Adjust the Python path in the launcher and the model paths in the training scripts and metrics files for your machine. The local Qwen3 4B base belongs in `ad-prompt-ai/training/hf-qwen3-4b`. The V6 launcher expects separate trained PEFT adapters for the story planner and cinema writer. Model weights, private examples, local dependencies, personal media and third-party datasets are excluded.

## Training

The [V6 source directory](ad-prompt-ai/training/v5/director-v6) contains the training and inference code. The [cinema dataset](ad-prompt-ai/training/v5/director-v6/cinema.txt) has 12 original films with six shots each. The split uses 10 films for training, one for validation and one for testing. [Training metrics](ad-prompt-ai/training/v5/director-v6/cinema/metrics.json) measure token loss on this small split. Review the generated scenes for product accuracy and physical continuity before production.
