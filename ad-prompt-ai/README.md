# Ad Prompt Studio

Double-click **Start Studio.cmd** to open the Windows desktop window. It uses Windows desktop controls, the installed Node.js and local Ollama. Close the desktop window when you finish.

1. Enter a short product brief. Include the visual features the generator must preserve and the purpose of the ad.
2. Choose a still image, a vertical Reel or landscape video. Video defaults to 15 seconds.
3. Generate three concepts and develop one into a production prompt.
4. Edit directly or request a revision. Copy the result or download it as text.
5. Use **Save approved example** or **Save approved concept set** after review. Each action adds one conversational prompt/completion row to **approved-examples.jsonl**, matching the Hugging Face TRL dataset format. Keep company examples on this PC unless you have permission to share them.

V4 generates locations and concepts locally from text. Use **Product brief** for the subject, accurate visible features and campaign goal. Use **My direction** for your preferences, such as “Winter anniversary in an alpine cabin. Warm amber colors. No water. No flowers.” That field is optional. After successful concept generation its value is saved in **my-direction.txt** for the next launch. Clear it and generate again to reset it. This project folder is under OneDrive, so check your sync settings for confidential briefs.

V4 keeps the last 30 settings and actions in **original-history.json** to reduce repetition. New concepts are sampled on each request. Similar ideas and occasional continuity errors are possible. Check the result before rendering. The app supplies timing, the original brief and motion safeguards. There is no fixed set catalog in V4. It reads text only. Saved approvals add data for later training.

The model selector is **active-model.txt**. Use **ad-prompt-studio:qlora-v4** for open-ended generation. To roll back, change the file to **ad-prompt-studio:qlora-v3**, **ad-prompt-studio:qlora-v2**, **ad-prompt-studio:qlora-v1** or **qwen3:4b** and restart. See [training notes](training/README.md).

V3 is for English product-only video prompts. Describe the product and visible details in short noun phrases. The trained adapter chooses from 12 physical settings and writes titles, connections and lighting. The app combines them with authored shot plans, motion cues and sound. Specific visual details must come from your text. The desktop app does not inspect photos. Check the chosen setting, product identity and movement before rendering. The status line identifies the concept route. Stills, revisions, unsupported briefs and insufficiently grounded choices use V2. Some V2 requests can retry with the original Qwen model.

V3 results are in **training/run-04/**. V2 uses a local example from **training/director-data/train.jsonl** for video concepts and shot instructions for expansion. Its results are in **training/run-03/**. The cached PyTorch installer is in **D:\Ad-Prompt-Studio-Cache**.

V4 stores weights at **D:\Ad-Prompt-Studio-Models** and uses **127.0.0.1:11440**. Earlier versions use **127.0.0.1:11439**. Ollama cloud features are disabled. Use **start.ps1 -Check** for a desktop check without updating history.
