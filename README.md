# KISSA Studio 5.2 | Windows x64

**[Download KISSA Studio for Windows](https://github.com/Pra-shant007/prompt-maker/raw/refs/heads/main/Kissa-Studio-5.2-Windows.zip)**

[Download only the Claude extension for an existing installation](https://github.com/Pra-shant007/prompt-maker/raw/refs/heads/main/Kissa5/Kissa-Studio-5.2.mcpb)

Create jewellery film prompts locally, with optional image understanding and creative refinement in Claude Desktop. This preview writes prompts. It does not render video.

## First run

1. Extract the entire archive to a writable private location. Keep this folder in place. Double-click **INSTALL.cmd** in Kissa-Studio. If using Git, clone this repo and use INSTALL.cmd at the root instead.
2. Setup downloads and verifies the runtime and public models on first use. The installer opens the extension if Windows has a handler, or selects it in Explorer. Approve the extension in Claude Desktop and select **the folder containing INSTALL.cmd, Nightfall4 and Nightfall41**. The extension runs code from that folder. Choose only a trusted installation.
3. In Claude ask **Call kissa_status and show the available versions.** Expect 4.0 Stable and 4.1 Preview. For offline prompts without Claude, double-click START.cmd or Nightfall41/START.cmd.

If needed, go to Claude Desktop Settings > Desktop app > Manage next to Extensions > Advanced settings > Install Extension and select Kissa5/Kissa-Studio-5.2.mcpb. Managed workspaces can block unsigned extensions. The MCP tools have been tested outside Claude. Actual Claude Desktop integration remains to be verified.

## Requirements

Windows x64, PowerShell, curl.exe, Microsoft Visual C++ x64 runtime, 15 GB free, 16 GB RAM recommended. Obtain approval before setup. First download is around 9-10 GB. Claude Desktop is separate. Run one prompt at a time. For NVIDIA loading errors run Nightfall4/INSTALL-CPU.cmd then retry INSTALL.cmd. Keep the PC awake.

## Daily use

Creative direction is built in. No separate Claude Project is required. Ask Claude to call kissa_status and check for connector 5.2.0. The default engine is 4.0 for product shots and 4.1 for adult stories when available. Use the word KISSA to help Claude select the connector.

Attach a product photo in Claude and ask "Use KISSA 4.1 for a 15-second Christmas couple advertisement. Review it and show the refined prompt." Claude passes a visual description to KISSA. For direct local vision copy a file using Kissa5/OPEN-REFERENCES.cmd and provide the filename instead. Claude can receive chat text, images and tool results.

Approval saves a local training example by default. Say "approve without training" to opt out. Preference pairs require an explicit comparison. Approval and revocation regenerate the local training exports. Back up manually modified exports before upgrading. No automatic weight training. See the [usage and privacy guide](Kissa5/README.txt).

## Upgrade and source

For an existing 5.0 or 5.1 installation, update the Claude extension using Kissa5/Kissa-Studio-5.2.mcpb and select your existing installed folder. Avoid extracting over personal files. Model weights, prompt history and private datasets are excluded from Git. Legacy Nightfall folder names keep the existing engines compatible.

~~~powershell
git clone https://github.com/Pra-shant007/prompt-maker.git
cd prompt-maker
.\INSTALL.cmd
~~~

To rebuild the distribution from a clone after setup run Nightfall4\.nightfall\python\python.exe Kissa5\release.py.
