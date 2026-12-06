# Setup

![Jarvis configuration templates, OS keyring credentials, binary manifest, and portable launch](../.github/assets/config-and-binaries.svg)

Run `START.cmd` to launch Jarvis. On first run (or if the environment needs repair), `START.cmd` automatically runs quiet setup (`tools/setup_local.ps1`), checks the SHA-256-selected portable in `desktop-bin/manifest.json`, and launches Jarvis immediately. If the desktop binary is missing, `START.cmd` offers to rebuild it via `BUILD.cmd`. Python services remain separate from the native executable; a lone EXE is not the entire installation.

Use `START.cmd --setup` (or `--repair`) to re-run environment setup with optional `-Python "C:\Path with spaces\python.exe"` or `-NonInteractive`, `START.cmd --cli <args>` for CLI diagnostics, and `BUILD.cmd` (or `BUILD.cmd --check`) to build the desktop binary. Pass application options directly to `START.cmd`, for example `START.cmd --model <supported-id>`. Cold startup preserves these application options after setup.

Configure provider credentials and endpoints in **Settings → Integrations**. Choose the shared chat model in **Models & Providers**. Select microphone, synthesis model and speaker in **Speech & Voice**. The camera is optional and off by default. Do not infer speech processing location from the selected chat model.

Chat and Files & Tools use the same agent capabilities, model configuration, uploaded library and approvals. Attach files from either composer. Select the correct Windows drive or WSL distribution before issuing filesystem/terminal commands.

F4 toggles microphone input; F6 selects text-only operation; F7 pauses/resumes speech; F9 stops speech. Agent Stop cancels the active agent request and its owned command tasks. Stopping speech is separate from stopping an agent or browser music.

Exit the running instance through the tray before updating. Launch again through `START.cmd`; do not overwrite a running executable or delete companion programs.

## Diagnostics

- Setup/repair: `data/logs/repair.log`.
- Startup: `data/logs/startup.log`.
- Native host: `data/logs/desktop-native.log`.
- Runtime/model logs remain beside their managed runtime directories.

Do not include credentials, private chats or uploaded files in diagnostic submissions. Advanced CLI options are documented in [CLI guide](CLI.md). Developers should follow [Development](DEVELOPMENT.md), not reinstall the environment for every test.
