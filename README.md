# KISSA Studio 5.0 | Claude Desktop preview

Generate jewellery film prompts locally on Windows x64, with optional Claude review. This is a prompt writer. Video rendering is separate.

## Fresh setup

1. Obtain approval for the software and custom extension on your PC. Allow 15 GB free, 16 GB RAM recommended, Windows PowerShell, curl.exe and Microsoft Visual C++ x64 runtime. Use a short private folder.
2. Clone from PowerShell or download and extract the GitHub ZIP.

~~~powershell
git clone https://github.com/Pra-shant007/prompt-maker.git
cd prompt-maker
.\INSTALL.cmd
~~~

3. Wait for setup to finish. First download is about 9-10 GB. Setup downloads verified public model files and a private runtime. Personal checkpoints, training data, images and prior user history are excluded. NVIDIA CUDA is selected when supported. If GPU loading fails, close the engine and use Nightfall4/INSTALL-CPU.cmd.
4. Optional offline check: double-click START.cmd for 4.0 Stable or Nightfall41/START.cmd for 4.1 Preview. Quit before using Claude. The Nightfall names are intentional.
5. In Claude Desktop open Settings > Desktop app > Manage next to Extensions > Advanced settings > Install Extension. Select **Kissa5/Kissa-Studio-5.0.mcpb**. Choose the **prompt-maker root folder** containing Nightfall4 and Nightfall41 as the trusted installation. The connector runs code from this folder. Keep it at the same path. Managed workspaces may block unsigned extensions.
6. Open a new Claude chat and ask "Call kissa_status and show available versions." Expect 4.0 and 4.1. No separate terminal is needed for Claude.
7. Open Kissa5/OPEN-REFERENCES.cmd and copy a product image there. In Claude ask "Use kissa_start with photo ring.webp, version 4.1, theme Christmas, adult cast, 15 seconds, 9:16. Poll kissa_result every 15 seconds until complete. Show the original verbatim and propose a separate revision." Use the exact filename and provide product details.

Read the [full workflow, consent, privacy and rollback guide](Kissa5/README.txt). In this checkout the extension and reference shortcut are in Kissa5. Claude can receive chat content, product descriptions and generated text. Local exports do not retrain the weights. The MCP tools were tested locally outside Claude Desktop. Host integration remains to be verified.

## Development

After setup, rebuild the extension with Nightfall4\.nightfall\python\python.exe Kissa5\build.py. The connector uses the installed Python environment and Claude Desktop Node runtime. No npm install required.
