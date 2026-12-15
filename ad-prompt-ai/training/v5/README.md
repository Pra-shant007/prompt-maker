# V5 · Training 01

Open **V5 Training Status.cmd** in the project root to inspect the current job. The live file is [training-01-status.json](training-01-status.json). The worker writes the detailed log, resumable optimizer state and candidates to **D:\Ad-Prompt-Studio-V5\training-01**. It never changes either desktop installation.

The starting weights come from Pilot 01. The first mixed batch has 127 supervised rows. They consist of 50 V4 rehearsal examples, 24 pilot examples, 10 new story pitches, 10 shot plans, 10 repairs and 23 camera examples. The camera guidance comes from the credited source below. The corresponding commercial shots were written for this project. The 18 comparison pairs cover the same 8 pilot and 10 new treatments. All comparisons are synthetic. No human ratings are inferred. This is an intermediate batch, well short of the 2,000–5,000 example goal.

The run uses two supervised epochs with four examples per optimizer update, then one preference pass. The preference pass uses a length-normalized logistic objective on the changed shot, with reference margins cached from the selected supervised checkpoint and a small supervised anchor. It uses the synthetic comparisons to encourage the plausible shot. It is distinct from full-response DPO. The batch builder checks duplicate records and disjoint brief text across splits. Six validation rows represent only two separate campaigns. The six final test rows cover two further campaigns and are scored only after checkpoint selection. A candidate must lower validation token loss without losing a comparison win. This conservative screen cannot establish creative quality. Assess fresh generations before deployment.

The supervisor releases GPU memory by exiting the training process if either desktop port opens. It checks again every 45 seconds. When the GPU is free, it resumes at the most recent saved boundary. It checkpoints every 24 supervised rows, every six preference pairs and at stage boundaries. An interrupted partial interval is repeated. Create a file named **PAUSE** here for a manual pause and remove it to continue. To end the supervisor while paused, create **STOP** as well. If Windows restarts, run **launch.ps1** again with both flags absent. Do not change the frozen batch during training.

## Pilot 01

The pilot is complete and the checkpoint is separate from both V4 launchers. The desktop demo remains on V4. The first V5 adapter is stored in **D:\Ad-Prompt-Studio-V5\pilot-01\best\adapter**. It needs integration and generation tests before release.

## What changed

The V4 training adapter was widened from rank 8 to 64. The scale stayed at 2. New A rows were randomly initialized, and the matching B columns started at zero. The preparation script verified the original A and B slices on all 144 projections. This preserved the initial update while allowing all 47,185,920 adapter parameters to train.

The first batch uses ten original, synthetic film treatments. Each yields a concept, a timed plan and a correction task. Eight treatments cover seven training products. Two treatments cover two separate validation products. The duplicate training product intentionally has contrasting briefs. The correction task teaches a replacement shot from a bad draft. Separate preference pairs have been prepared, and no preference optimizer has been run.

## Evidence

| Measurement | V4 starting point | After epoch 1 | After epoch 2 |
|---|---:|---:|---:|
| Token-weighted validation loss | 2.5707 | 2.4556 | 2.4352 |
| Corrected shot preferred on two validation pairs | 2/2 | Unmeasured | 2/2 |

The pilot used a learning rate of 0.00003, four examples per optimizer step and a measured peak of 3.72 GiB of allocated GPU tensors. The two examples compared a closed honey pot and a suspended pendant. Both versions gave the corrected shot lower average token loss than the flawed one. These pairs share products with validation and differ in length. They do not establish a creative quality advantage. See [metrics](pilot-01-metrics.json), [pair scores](pilot-01-pairs.json) and [split checks](audit.json).

## Next batch

The [AI Video Camera Movements dataset by FueledByImagination](https://huggingface.co/datasets/FueledByImagination/ai-video-camera-movements/blob/bcd795595541c556e02ae7f4cb94a25c8ac54bbc/data/camera-moves.csv) is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The unmodified text CSV is stored in camera-source.csv. The review file selects 23 of 43 camera moves, omits media links and normalizes durations and exclusions. These references did not enter the pilot. Use them to check whether camera paths and requested shot lengths are compatible. Keep locations open-ended.

Before promotion, collect more reviewed, varied concepts and fully developed shots. Group splits by product and campaign. Keep a separate untouched test set. Compare multiple seeds on V4 and V5 against the same short briefs, with no post-processing and then with the application guardrails. Score all first choices for product identity, motion, continuity, preference adherence, story and variety. Review the weakest outputs before increasing rank or releasing a checkpoint.

## Reproduction

From this directory, use Node for build.mjs and the local Python 3.12 runtime for audit.py. For a new experiment pass a fresh folder on D to prepare.py with the initial subfolder appended. Pass the parent experiment folder to pilot.py and then compare.py. The comparison script writes its result into this directory. Use a fresh filename before a new comparison. Desktop activity on ports 11440 and 11441 stops the pilot between examples. Stopped jobs do not automatically resume.
