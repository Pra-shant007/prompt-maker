# Nightfall 2.0 | Local Windows pilot

## Install once

1. Clone this repository to a writable local folder outside OneDrive if possible. A short path such as `C:\AI\prompt-maker` works well.
2. Double-click **INSTALL.cmd** with internet connected. Keep the window open until **Setup verified** appears. Windows may ask for administrator approval for the signed Microsoft VC++ runtime if it is missing.
3. Double-click **START.cmd**, choose **2**, and describe your ring in English. No reference video is required. After setup, generation works offline.

Use current Windows 10/11 x64 with built-in curl and PowerShell. Allow **14 GB free disk space** and plan for **16 GB RAM** or more. A fresh download is roughly 9–10 GB. The installer uses CUDA 12.4 on detected NVIDIA cards with at least 4 GB VRAM and driver series 551 or newer. Update your driver first. Other systems use the slower CPU build. Close games and GPU-heavy apps during setup and generation.

The private Python 3.12 runtime, NumPy, OpenCV, llama.cpp b13665 and downloaded models live under `.nightfall` in this checkout. No separate Python, Ollama, CUDA toolkit or account is required. Pinned Qwen3.5 9B, 4B and 4B vision projector files come from the Ollama registry. Existing matching Ollama blobs and the original workstation cache are reused in place after SHA-256 verification. Keep those files available. The project does not distribute private training weights or media.

If interrupted, run **INSTALL.cmd** again. It checks cached files and resumes partial model downloads when the server supports it. If model startup fails, check `Nightfall2/engine.log`, available RAM and NVIDIA drivers. Rerun setup after moving the folder or removing an external cache. Do not copy an installed runtime between PCs.

## Use Nightfall

1. Place the videos directly beside START.cmd or inside Nightfall2/References. Use MP4, MOV, M4V, AVI, MKV or WebM files downloaded to disk.
2. Choose **1** to scan. Run the scan again after adding or removing files. Scanning is manual. The SHA-256 index reuses matching files. No originals are moved. Each clip creates a contact sheet and visual notes under library. Estimated cut candidates come from sampled frame differences and can include lighting changes. The vision model sees 12 stills, not continuous motion or sound.
3. Choose **3** to view Library.html. All clips in the two intake locations are treated as candidate inspiration, so keep unrelated videos elsewhere. Cached notes and contact sheets remain on disk if a file leaves the catalog. The folder is under OneDrive and Windows sync settings still apply.
4. Choose **2** to write a new English treatment. Enter an accurate English ring description and optionally paste a product image path. Written details take priority. Review image predictions, especially stone identity, mount, finish and counts.
5. Each run has its own folder in Nightfall2/runs. Check Prompt.txt, result.json, review.json and, if present, recheck.json. A clean automated check does not establish physical accuracy. Option **4** opens the runs folder.

The prototype uses the existing local Qwen3.5 9B for ideas and writing and Qwen3.5 4B for vision, ranking and review. It does not change Nightfall 4B weights. Retrieval uses word overlap with the brief and visual description. Up to three matching emotion and technique notes inform brainstorming. With no matches, generation continues without reference notes. No clip is used for weight training.

The timeline uses 4–6 shots based on storyboard length. A local timeline sets a six-second reveal and a three-second closing shot with a 36-frame final hold. One revision is allowed before further issues are flagged. Run one GPU job at a time.
