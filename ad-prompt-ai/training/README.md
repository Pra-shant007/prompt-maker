# Local ad-prompt fine-tuning

## V4 original concepts

V4 branches from the V2 adapter in run-03, before training on the set selector. It uses the same 4-bit Qwen3 4B training checkpoint. The 50 training rows are 44 individual pitches and six shot plans. The seven validation rows are six pitches and a shot plan. The source material is synthetic. Some of the examples also appeared in V2 with a different task format. Validation loss is a format and prediction check, not an independent creativity score.

From this folder, rebuild the training split with `node build-original.mjs`. The training-only files are personal.txt, director.txt and creative-examples.txt. Original training command below. Use a fresh output directory for an experiment.

    python train.py --data original-data --resume run-03/adapter --max-tokens 1200 --epochs 2 --lr 0.00006 --output run-05

V4 generates one pitch at a time. It sees the product description, personal direction, aspect ratio, duration and up to seven recent or rejected ideas. The app checks keyword overlap with the last 30 entries plus current attempts. This limits repetition without guaranteeing semantic novelty. The selected concept is passed to the model to develop the shot plan. The format, original brief, saved preferences, shot times and a default rotation instruction when applicable are added by the app. There is no lookup of V3 sets or authored shot sequences in V4.

The local V4 model store is on D drive. With V4 running, use `node check-original.mjs` to generate a timestamped test directory under run-05 without updating the desktop history or user preferences. The test records raw responses, including discarded attempts. The first ring input is the earlier text description, not an image upload.

## V3 product film experiment

V3 continues V2's attention adapter. The new model tasks are choosing three physical sets, naming the films, copying a visible detail, explaining its visual connection to each set, and lighting one detail. The studio assembles the final film using the authored plans in `sets.mjs`, the brief, timed beats and the chosen model responses. This is a combined result. The model alone does not write every sentence. Sets are limited to twelve. The desktop history excludes recent sets when enough alternatives remain. Stills, revisions and some custom briefs continue to use V2.

The 48 synthetic training rows describe 12 products. Eight separate rows cover a comb and binoculars for validation. The previous ring, the sunglasses, the pen and the tea tin do not occur in this new training split. Regenerate it with `node craft.mjs` in this folder. Use the same local Python environment as V2. Original run command below. Choose another output directory to preserve the release.

    python train.py --data craft-data --resume run-03/adapter --max-tokens 1200 --epochs 3 --lr 0.00007 --output run-04

To test the installed V3 tag while the studio engine is running, run `node check-craft.mjs` here. It uses seed 224, selects the first concept in every case and fails on fallback. Each timestamped check folder contains raw model responses, selected plans and assembled text. The repeat test carries the first ring's history. The automated assertions check structure and some constraints. A human or reviewer still needs to judge whether the pictures make sense.

The review rubric uses the prior seven equally weighted categories. An 8 requires accurate supplied details, motivated camera changes, a product-related setting, a visible cause and payoff, a visual metaphor, specific light/grade/sound cues, and physically consistent timing. A contradiction in the product or action needs correction even when the numerical mean passes. Scores apply to the tested prompts only, not rendered video.

The project uses `unsloth/Qwen3-4B-bnb-4bit` as its local training checkpoint. This is a four-bit derivative of `Qwen/Qwen3-4B`, the base used by the existing `qwen3:4b` runtime. `hf-qwen3-4b/revision.txt` records the downloaded Hugging Face revision.

`creative-examples.txt` contains original sample ad concepts. `build-dataset.mjs` turns them into concept sets, image prompts, video prompts, and revisions. It adds user-approved examples from the studio and keeps three products in `eval.jsonl` out of training. `public-shots.txt` records six adapted still-photography examples from [CC0 DiffusionDB](https://huggingface.co/datasets/poloclub/diffusiondb), along with the original row identifiers. No local media is uploaded.

`train.py` uses completion-only loss, frozen four-bit weights, and LoRA matrices in the Qwen3 attention projections. It saves the adapter with the lowest held-out loss. Held-out loss measures how well the model predicts the desired answers. The product examples in `compare.mjs` are a separate check on story variety and fidelity.

## First release

The first pass used 127 rows for two epochs with a 1,152-token limit. Validation loss moved from 3.9148 to 1.9216 and then 1.6442. The second pass resumed the best adapter at a learning rate of 0.00002 with a 1,200-token limit. It covered the five longer examples and 24 earlier rows for one epoch, reaching 1.6077. Both passes used the same 15 validation rows. These numbers describe completion prediction on the training runtime. They do not measure creative quality or the final merged model.

The installed Ollama version rejected separate adapters. After exporting the PEFT weights, `merge.py` adds the scaled LoRA updates to 144 projections in a separate copy of the local Qwen3 4B model. It stores those projections in Q8_0 and preserves the other tensors. Keep `run-02/adapter` for future fine-tuning. The merged model lives in the studio's Ollama store. The intermediate merged.gguf can be rebuilt.

## Further training

The director experiment in `run-03` resumes the V1 PEFT adapter from `run-02`. It uses 12 new synthetic training completions for six products and 42 examples selected from the earlier dataset. Eight validation completions cover four other products. The validation sets differ between V1 and V2, so compare the resumed and later losses within run-03 only. Neither validation loss nor the automated tests score originality.

To reproduce the director dataset from this folder, run `node director.mjs`. Train with the project's Python 3.12 environment using `python train.py --data director-data --resume run-02/adapter --max-tokens 1200 --epochs 2 --lr 0.000045 --output run-03`. This command replaces the run-03 experiment files. Use a fresh output path for further experiments. The registration command `./register-adapter.ps1 -RunName run-03 -Compare` exports the V2 tag, checks the installed copy, and tests ring, tea and bell prompts with the fallback disabled. These checks use the updated text instructions along with the weights. The original ring test used a text description of the photo, with no fixed seed. The new test uses the same brief and seed 224. Differences reflect the entire system.

## Original V1 workflow

From the studio folder, run `node training/build-dataset.mjs` to rebuild the dataset after reviewing your approvals. Run `training/run-local.ps1` for a fresh two-epoch run at 1,200 tokens. The trainer uses Python 3.12, the staged CUDA libraries and the downloaded checkpoint. It writes a timestamped run folder. Check its log for skipped examples and compare its metrics before deployment. Running `training/register-adapter.ps1 -RunName run-YYYYMMDDHHMMSS -Compare` with the actual folder name replaces the local tuned tag and tests it against the original. The base tag stays available.
