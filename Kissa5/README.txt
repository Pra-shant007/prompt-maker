KISSA STUDIO 5.2   /   CLAUDE DESKTOP PREVIEW   /   WINDOWS x64

This is a unsigned custom extension. No separate Kissa interface is required.
It uses the existing 4.0 Stable or 4.1 Preview writer, vision and reviewer. No weights are included.
It has not been verified inside Claude Desktop. A managed account may block custom extensions.
Obtain permission from the PC owner and your organization before setup.

The original Nightfall engine names remain in setup screens and local storage for compatibility.

SETUP
1. Already have Nightfall 4.0 or 4.1? Keep your existing Nightfall4 and Nightfall41 folders together.
   You only need Kissa-Studio-5.2.mcpb. Never extract over an existing installation.
   For a new machine extract the full ZIP to a short writable private folder.
   With permission, run the top-level INSTALL.cmd once. See Nightfall4\READ-ME.txt for
   prerequisites. Allow 15 GB free and a 9 to 10 GB model download.
2. In Claude Desktop for Windows open Settings > Desktop app > Manage next to Extensions
   (older versions use Settings > Extensions). Open Advanced settings > Install Extension.
   Select Kissa-Studio-5.2.mcpb and review permissions. Choose the trusted parent folder
   containing Nightfall4 and Nightfall41. This will run Python and code from that folder.
   Never choose an untrusted folder. There is no need to edit Claude config files.
3. Start a new chat. Ask "Use kissa_status and tell me which engines are available."
   Expect 4.0 and 4.1. If unavailable, check the selected folder, setup and Claude policy.
4. No Claude Project instructions are required. Enable Kissa Studio. If Claude skips it, start the brief with "Use KISSA". Product shots default to 4.0 and adult narratives to 4.1. Drop the product image directly in Claude chat. Say "Use KISSA to create a 15 second Christmas couple film from this photo. Show only the refined prompt." Claude inspects the image, passes a visual description to kissa_start and reviews the draft. The original pixels do not transfer to the local writer. For local vision use OPEN-REFERENCES.cmd instead.
5. Approve the displayed version to save a local SFT training example, or say "approve without training". DPO requires an explicit comparison of both versions. Approving a revision replaces the prior selection for that job. Preferences remain opt-in. The assistant must call kissa_approve. Check kissa_status for training_examples. Keep confirmations on.
6. Approval and revocation rebuild the local Training exports from the feedback database. Back up any manually edited exports first. Training is not automatically run. Ask for kissa_forget with the job ID to revoke. Local drafts and chat history remain separate.
7. Claude may require additional tool confirmations. If interrupted, ask to resume polling the latest job. No separate cloud API runs in the background.

PRIVACY AND ROLLBACK
Data is stored as local files under %LOCALAPPDATA%\Nightfall5, including drafts, feedback,
jobs, images you copy, logs, history and exports. Do not send that folder to others.
Chat text, requested results, visual descriptions and tool calls can reach Claude.
The extension has no independent cloud API. Use only company-approved material.
Disable or remove the extension in Claude to return to Nightfall4\START.cmd. This does
not erase local records. Forget removes an approval only. Remove private local files
separately if needed while the extension and workers are stopped.
