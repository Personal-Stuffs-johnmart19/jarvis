# Verification and release boundaries

Updated 2026-12-06. Evidence applies to the named source, artifact and exercised paths. See [Development](DEVELOPMENT.md) for focused checks and [the roadmap](ECOSYSTEM_ROADMAP.md) for remaining work.

## Selected Windows portable

- Build source: `054ff978ff7a50e5fc71a448f5e58045efabe459` (Dependabot PRs #23–#26 merged: `nix 0.32.0`, `windows-sys 0.101.0`, `python-compatible`, `ai-sdk`).
- Portable: `jarvis-desktop-8e88a26271e02b1039545a8495f7ef9dab8d8e9f0fd1be123e6c8c757be455bb.exe` (28,357,632 bytes; PE `CompanyName`: `johnmart19`, `ProductName`: `Jarvis`).
- SHA-256: `8e88a26271e02b1039545a8495f7ef9dab8d8e9f0fd1be123e6c8c757be455bb`.
- One optimized build completed in 650.7 seconds (`./tools/checks/agent.ps1 -Build`: `agent-unit` 17.7s, `typescript` 15.3s, `desktop-build` 650.7s, plus `cargo metadata --locked --filter-platform x86_64-unknown-linux-gnu`). Subsequent release-document changes do not change embedded application inputs.
- The manifest selects the latest portable and retires obsolete root `jarvis-desktop-9fea302d71702d819ed7429a2c38794a1dc4de5ce2ea0ae92416a9a032ce6262.exe`. The required terminal companion remains `desktop-bin/companions/terax/2e2471fb833e097d/terax-cli.exe`, SHA-256 `2e2471fb833e097d0edd8f0dc525f1dcd02ed0dc3254110acbbb5a871bd8ed51`, with its upstream notices. Python packages, engines and model weights remain separate.

## Upstream sync (Kaizumi `8085f243` + Terax AI `8294501d`) and PR integration verification

- **Upstream syncs**:
  - **Kaizumi** (`b5b1fda`, synced to `8085f243dd0d0a44603bd8e74d8f822ed8a88836`): enforced confirmation token TTL (`600s`) and `MAX_PENDING_TOKENS` (`128`) burst pruning in `safety.py`; added blocked Windows command patterns in `actions/cmd_control.py` (fixing upstream's `-enc` word-boundary regex to `(?:^|\s)-enc(odedcommand)?\b`); updated `telegram_bot.py` command descriptions to English and `actions/wake_word.py` docstring. Verified with offline Python assertions.
  - **Terax AI** (`c3d372d`, rebased to `8294501d08f5e875bd28567ec813f5b86e8f7370`): ported all 31 upstream commits (`f7bee29d..8294501d`) onto `apps/desktop/workbench/src` (Ghostty terminal selection/WebGL/clipboard/paste/link fixes, Markdown preview local images/links/anchors/watch ordering, Windows drive-root `pathParent.ts`, scoped command palette search, tab pointer/wheel/Git-graph fixes, keyboard-accessible shortcut recording, modal border-radius, OpenAI/DeepSeek/Groq model updates, and stale Groq autocomplete migration) while preserving Jarvis host IPC, localization, and shared Google broker boundaries. Guarded Unix-only git test helpers in `workbench-core` for zero Windows compiler warnings.
- **Desktop frontend & agent contracts**: `./tools/checks/agent.ps1 -Build` passed (`agent-unit` in 4.7s, `tsc --noEmit` in 1.6s, Vite production build and optimized Rust portable build in 287.0s). Localization and branding audits (`tests/agent/test_localization_audit.mjs`, `tests/agent/test_ui_branding_audit.mjs`) passed (13/13).
- **Native Rust host & workbench-core**: `cargo metadata --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu` passed; `jarvis-desktop` tests passed (22/22, 0 warnings); `jarvis-workbench-core` tests passed for `fs::watch` (38/38 against `notify 9.0.0`), `archives` (6/6), and `mcp_client` (28/28 against `rmcp 3.12.1` + `process-wrap 11`).
- **Tree hygiene**: `tools/ci/check-public-tree.mjs` and `git diff --check` passed.

## Limits

This dependency-refresh build ran offline agent unit tests, TypeScript, Vite build, `pnpm audit`, locked Cargo metadata, Rust `jarvis-desktop` + `workbench-core` (`fs::watch`, `archives`, `mcp_client`) tests, and the full optimized Windows portable build; bundled WebView2 UI QA (`tests/desktop/qa_services.py --bundled-assets`) was not re-run in this fresh clone because no local Python QA virtual environment was provisioned (it last passed end-to-end at `81d7f36`). No real cloud model API calls, live providers, personal Chrome/media/microphone operations, or OCR hardware runs were used. Configured integrations and downloaded model weights remain separate; [Speech](SPEECH.md) owns CPU/Vulkan and model-asset limits.

Synchronous network cancellation remains cooperative; remote MCP cancellation does not promise rollback. URL validation does not pin transport DNS/proxy destinations, and filesystem mutations are not a complete capability sandbox. Other operating systems require separate native GUI/lifecycle verification. Keep private credentials, chats, models and user data outside the public tree; follow [Security](../.github/SECURITY.md).
