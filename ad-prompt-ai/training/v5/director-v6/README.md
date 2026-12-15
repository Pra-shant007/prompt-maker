# Director V6 local run

Use V6 Training Status.cmd in the project root. After the worker exits successfully open V6 Prompt Studio.cmd. Enter an English product description and choose whether it should turn. The console writes each 15-second vertical prompt to personal in its own timestamped directory. The main desktop application's settings are unchanged.

The archive contributes 65 movement references. Each reference maps to an original ad or camera study in source_map.jsonl. The studies include the supplied movement text as input. Full films use the movement as creative guidance during authoring and need no director tag at inference. The 475 narrative examples are excluded from training. This is a private local experiment. The archive contained no explicit dataset license.

Training starts each trial at the V5 refined-3 adapter. It mixes all 18 new full films with subsets of the 40 camera studies and 20 earlier product films. Trials vary learning rate, effective batch size, sample mix and shuffle order. Completion-only QLoRA uses rank 64 on the local 4-bit Qwen3 4B base. A trial stops after a non-improving epoch or three epochs. The worker reserves approximately ten minutes of the five-and-a-half-hour budget for final evaluation. A STOP file in this directory ends the loop at a safe boundary. Leave the computer powered on.

The weighted relative token loss uses 55% new film validation, 15% camera studies and 30% earlier validation. Selection requires better new-film loss and less than 4% relative regression on earlier validation. A single additional film is reserved for comparison at start and finish. The validation set is small and repeated selection can overfit it. These numbers cannot establish a creative rating. The selected path in status.json remains V5 if nothing passes.

Compare baseline and candidate using the same four product descriptions, seed 224 and generation settings. Only valid four-shot responses get readable text files. Inspect raw outputs for failures. Check whether the product stays intact, all movement has a cause, the location reflects the product, and the ending is physically achievable.
