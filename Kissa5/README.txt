KISSA STUDIO 5.0   /   CLAUDE DESKTOP PREVIEW   /   WINDOWS x64

This is a private, unsigned extension. No separate Kissa interface is required.
It uses the existing 4.0 Stable or 4.1 Preview writer, vision and reviewer. No weights are included.
It has not been verified inside Claude Desktop. A managed account may block custom extensions.
Obtain permission from the PC owner and your organization before setup.

The original Nightfall engine names remain in setup screens and local storage for compatibility.

SETUP
1. Already have Nightfall 4.0 or 4.1? Keep your existing Nightfall4 and Nightfall41 folders together.
   You only need Kissa-Studio-5.0.mcpb. Never extract over an existing installation.
   For a new machine extract the full ZIP to a short writable private folder.
   With permission, run Nightfall4\INSTALL.cmd once. See Nightfall4\READ-ME.txt for
   prerequisites. Allow 15 GB free and a 9 to 10 GB model download.
2. In Claude Desktop for Windows open Settings > Desktop app > Manage next to Extensions
   (older versions use Settings > Extensions). Open Advanced settings > Install Extension.
   Select Kissa-Studio-5.0.mcpb and review permissions. Choose the trusted parent folder
   containing Nightfall4 and Nightfall41. This will run Python and code from that folder.
   Never choose an untrusted folder. There is no need to edit Claude config files.
3. Start a new chat. Ask "Use kissa_status and tell me which engines are available."
   Expect 4.0 and 4.1. If unavailable, check the selected folder, setup and Claude policy.
4. Optional image analysis. Run OPEN-REFERENCES.cmd and copy a JPG, PNG or WebP under
   20 MB there. Use only its exact filename. A Claude chat attachment is not automatically
   accessible to the local model. Alternatively ask Claude to describe it in the brief.
5. Use one generation at a time. Keep this PC awake and avoid running other local models.

EXAMPLE
Use Kissa 4.1 with photo ring.webp, theme Christmas, adult cast, 15 seconds, 9:16.
Rose gold solitaire, six prongs, round brilliant diamond, pave shoulders and pierced gallery.
Start the job, then poll kissa_result with wait_seconds 15 until ready.
Show the original verbatim, including warnings. Review whether the couple's shared
history is visible without dialogue. Write a separate improved prompt and submit it to
kissa_review with a reason. Fix any checks. Ask me before saving a preference or pair.

For stable product-only work ask for 4.0, cast product, empty theme. Use consistent theme
and cast fields for memory. Request use_memory false to skip preferences. Past concepts
can still influence novelty. Claude may pause tool calls. Ask "Check my latest Kissa
job using kissa_history and kissa_result." Restart interrupted jobs manually.

FEEDBACK
Say "Approve the revision. Remember slower reactions for Christmas adult stories.
Include this exact pair in my local training dataset." Only do so for work you can use.
Approvals are chat instructions and tool arguments, not an independent consent dialog.
Keep tool confirmations enabled for approve, forget and export. Check job and revision IDs.
Approval replaces the last choice for one job. Up to three recent matching short notes
are reused. Ask for kissa_memory to inspect and kissa_forget to revoke a choice.
Ask to export consented training pairs with kissa_export. It replaces sft.jsonl and
dpo.jsonl in Training. Export again after revocation. Review rights and quality manually.
No scheduled retraining, weight changes or background Claude API requests occur.
Claude supplies creative corrections in chat. Local revision checks are limited to
timings, format, theme, selected product details and CTA. They cannot certify quality.

PRIVACY AND ROLLBACK
Data is stored as local files under %LOCALAPPDATA%\Nightfall5, including drafts, feedback,
jobs, images you copy, logs, history and exports. Do not send that folder to others.
Chat text, requested results, visual descriptions and tool calls can reach Claude.
The extension has no independent cloud API. Use only company-approved material.
Disable or remove the extension in Claude to return to Nightfall4\START.cmd. This does
not erase local records. Forget removes an approval only. Remove private local files
separately if needed while the extension and workers are stopped.
