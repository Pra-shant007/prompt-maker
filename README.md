# Nightfall 2.0  /  Local pilot

Double-click **START.cmd** in this folder.

1. Place the videos directly beside START.cmd or inside Nightfall2/References. Use MP4, MOV, M4V, AVI, MKV or WebM files downloaded to disk.
2. Choose **1** to scan. Run the scan again after adding or removing files. Scanning is manual. The SHA-256 index reuses matching files. No originals are moved. Each clip creates a contact sheet and visual notes under library. Estimated cut candidates come from sampled frame differences and can include lighting changes. The vision model sees 12 stills, not continuous motion or sound.
3. Choose **3** to view Library.html. All clips in the two intake locations are treated as candidate inspiration, so keep unrelated videos elsewhere. Cached notes and contact sheets remain on disk if a file leaves the catalog. The folder is under OneDrive and Windows sync settings still apply.
4. Choose **2** to write a new English treatment. Enter an accurate English ring description and optionally paste a product image path. Written details take priority. Review image predictions, especially stone identity, mount, finish and counts.
5. Each run has its own folder in Nightfall2/runs. Check Prompt.txt, result.json, review.json and, if present, recheck.json. A clean automated check does not establish physical accuracy. Option **4** opens the revised pilot.

The prototype uses the existing local Qwen3.5 9B for ideas and writing and Qwen3.5 4B for vision, ranking and review. It does not change Nightfall 4B weights. Retrieval uses word overlap with the brief and visual description. Up to three matching emotion and technique notes inform brainstorming. With no matches, generation continues without reference notes. No clip is used for weight training.

The timeline uses 4–6 shots based on storyboard length. A local timeline sets a six-second reveal and a three-second closing shot with a 36-frame final hold. One revision is allowed before further issues are flagged. Run one GPU job at a time. The included Windows launcher depends on this PC's Python, existing model blobs and llama-server installation. Pilot data in Nightfall2/pilot3 is separate from incoming reference videos.

## Local Python runtime

$py = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
