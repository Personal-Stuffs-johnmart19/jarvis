# Jarvis visual maps and folder directory

Look up paths and responsibilities across every folder in Jarvis. The standalone SVGs show how the components connect and contain selectable text. Regenerate or verify them with `python tools/render_visual_maps.py --check`.

| Area | Location | Used for |
| --- | --- | --- |
| Launch & setup | [START.cmd](../START.cmd) | Auto-checks environment, verifies `desktop-bin/manifest.json`, and launches Jarvis |
| Build from source | [BUILD.cmd](../BUILD.cmd) | Builds React/Vite frontend and Tauri Rust release binary into `desktop-bin/` |
| Desktop application | [apps/desktop/](../apps/desktop/) | React shell, Terax workspace, and Tauri Rust host + `workbench-core` |
| Python assistant | [backend/](../backend/) | Stdio host, 53 tools, agent planner/approvals, memory, speech, and vision |

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/hero.svg)

## Repository folder map

Every tracked file in Jarvis belongs to one of seven top-level folders plus the root launchers.

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/repository-map.svg)

| Folder | Path | Used for |
| --- | --- | --- |
| Desktop app | [apps/](../apps/) | React/TypeScript frontend, embedded Terax workbench, and Tauri Rust host |
| Python backend | [backend/](../backend/) | Local runtime (`local_mode`), agent orchestration (`agent`), 53 tools (`actions`), `memory`, and `vision` |
| Configuration | [config/](../config/) | Example JSON templates (`api_keys`, `guardian`, `smart_home`); live secrets stay in OS keyring |
| Shipped binaries | [desktop-bin/](../desktop-bin/) | Manifest-selected portable EXE and required `terax-cli.exe` companion |
| Documentation | [docs/](README.md) | Operating guides, contracts, audits, third-party notices, and visual map tables |
| Tests & QA | [tests/](../tests/) | Offline agent/UI contracts, pytest service tests, WebView2 QA, and synthetic fixtures |
| Build & tooling | [tools/](../tools/) | Setup/build scripts, hidden console launcher, Python locks, checks, CI, and benchmarks |

## Surfaces and capabilities

![Jarvis surfaces and shared policy](../.github/assets/workspace.svg)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/workspace.svg)

| Surface | Location | Used for |
| --- | --- | --- |
| Chat & Voice | `apps/desktop/src/` | Streaming chat, voice toggle (`F4`/`F7`/`F9`), and shared suggestions |
| Files & Editor | `apps/desktop/workbench/src/` | Windows/WSL file explorer, live unsaved editor context, and interactive AI diffs |
| Terminals & Utilities | `apps/desktop/src-tauri/workbench-core/` | Ghostty WebGL PTY terminals, `terax-cli`, archives, and process cleanup |
| Documents & RAG | `backend/local_mode/document_store.py` | Uploaded documents, embeddings, citations, and approved index rebuilds |
| Integrations & MCP | `backend/local_mode/chrome_mcp.py` | Provider connections, Chrome/Playwright browser control, and native `rmcp` servers |

## Runtime architecture

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/architecture.svg)

| Layer | Location | Used for |
| --- | --- | --- |
| Launcher | `START.cmd` · `backend/local_mode/launch.py` | Checks environment, verifies manifest hash, and spawns the Tauri host |
| Tauri native host | `desktop-bin/manifest.json` · `apps/desktop/src-tauri/` | Native window lifecycle, tray, global hotkeys, and stdio bridge |
| React & Workbench | `apps/desktop/src/` · `apps/desktop/workbench/` | Main shell, embedded settings, and Terax workspace UI |
| Rust native services | `apps/desktop/src-tauri/workbench-core/` | Filesystem watch, PTY, `rmcp` MCP client, archives, and managed downloads |
| Python stdio host | `backend/local_mode/desktop_host.py` | JSON-RPC bridge over private stdio to Python services and tools |

## Models, providers, and speech

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/models-and-speech.svg)

| Area | Location | Used for |
| --- | --- | --- |
| Cloud providers | `backend/local_mode/api_catalog.py` | Shared Google broker, OpenAI, Anthropic, xAI, Groq, DeepSeek, Mistral |
| Local runtimes | `backend/local_mode/managed_chat.py` | Managed `llama.cpp` (Vulkan/CPU), LM Studio, Ollama, OpenAI-compatible |
| Speech input (STT) | `backend/local_mode/whisper_voice.py` | Vosk, Whisper, Whisper.cpp loopback, OpenAI/Groq transcription |
| Speech output (TTS) | `backend/local_mode/tts_models.py` | Supertonic (`audio.cpp`), Qwen3, Piper ONNX, Silero, Gemini voice |

## Approvals and safety boundaries

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/safety-and-approvals.svg)

| Boundary | Location | Used for |
| --- | --- | --- |
| Policy & approvals | `backend/local_mode/safety.py` · `backend/agent/task_approval.py` | Explicit user approval queue, token TTL (`600s`), and burst pruning |
| Path & secret guards | `backend/local_mode/file_policy.py` · `credentials.py` | Canonical workspace boundaries, read-before-edit checks, and OS keyring |
| Process cleanup | `backend/local_mode/owned_process.py` · `results.py` | Owned command process-tree termination and recoverable result compaction |

## Desktop app (`apps/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/apps-desktop.svg)

| Module | Path | Used for |
| --- | --- | --- |
| Jarvis shell UI | `apps/desktop/src/` | Main window, navigation, embedded settings, i18n, and host IPC |
| Embedded workbench | `apps/desktop/workbench/src/` | Adapted Terax AI workspace (files, editor, terminals, git, agents) |
| Vite 8 + TypeScript | `apps/desktop/vite.config.ts` | Multi-entry production bundle (`index`, `workbench`, `workbench-settings`) |
| Tauri host binary | `apps/desktop/src-tauri/src/` | Native Windows app shell, tray icon, single-instance lock, and stdio bridge |
| Workbench Rust core | `apps/desktop/src-tauri/workbench-core/` | Native workspace, PTY, `rmcp` client, archives, and model downloader |

## Python backend (`backend/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/backend-services.svg)

| Package | Path | Used for |
| --- | --- | --- |
| Local runtime | `backend/local_mode/` | Desktop stdio host, service catalog, model routing, RAG, speech, and safety |
| Agent orchestration | `backend/agent/` | Task planner, executor, loop guard, resilience, queue, and approvals |
| Action tools | `backend/actions/` | 53 desktop, file, shell, browser, Gmail/Calendar/Drive, and office tools |
| Memory | `backend/memory/` | Persistent conversation and preference memory (`memory_manager.py`) |
| Vision & OCR | `backend/vision/` | Optional camera, Windows OCR, object detection, and face privacy pipeline |

## Config and shipped binaries (`config/`, `desktop-bin/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/config-and-binaries.svg)

| Area | Path | Used for |
| --- | --- | --- |
| Config templates | `config/*.example.json` | Sample layouts for API keys, guardian rules, and smart home endpoints |
| Binary manifest | `desktop-bin/manifest.json` | Pins the active `jarvis-desktop-<sha256>.exe` filename and SHA-256 |
| Terminal companion | `desktop-bin/companions/terax/` | Shipped `terax-cli.exe` required for terminal control integration |

## Documentation (`docs/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/docs-map.svg)

| Group | Files | Used for |
| --- | --- | --- |
| Core guides | `SETUP.md` · `CLI.md` · `ARCHITECTURE.md` | First-run setup, diagnostics, CLI flags, and system boundaries |
| Capability contracts | `MODELS.md` · `SPEECH.md` · `RAG.md` · `MCP.md` · `BROWSER.md` | Model/runtime limits, audio pipelines, document RAG, MCP, and browser |
| Development & audits | `DEVELOPMENT.md` · `AGENTS.md` · `LOCALIZATION_AUDIT.md` | Local check commands, repo rules, and translation coverage |
| Verification & notices | `VERIFICATION_CURRENT.md` · `NOTICE.md` · `THIRD_PARTY.md` | Portable provenance, upstream credits, and component licenses |

## Automated tests and QA (`tests/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/tests-suite.svg)

| Suite | Path | Used for |
| --- | --- | --- |
| Agent & UI contracts | `tests/agent/` | Offline Node/Vitest checks for tools, branding, localization, and approvals |
| Python service tests | `tests/python/` | Pytest coverage for `backend/local_mode/`, `agent/`, `actions/`, and `vision/` |
| Desktop WebView2 QA | `tests/desktop/` | End-to-end hidden WebView2 and stdio host scenarios |
| Synthetic fixtures | `tests/fixtures/` | Local mock MCP server and deterministic test data |

## Build, setup, and CI tooling (`tools/`)

[Standalone SVG](https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/tools-pipeline.svg)

| Area | Path | Used for |
| --- | --- | --- |
| Environment setup | `tools/setup_local.ps1` · `tools/setup/` · `tools/requirements/` | Venv provisioning, pinned Python locks, and capability checks |
| Build & companions | `tools/build_desktop.ps1` · `tools/integrations/` | Vite + Cargo release build, manifest update, and `terax-cli` packaging |
| Checks, CI & audits | `tools/checks/` · `tools/ci/` · `tools/benchmarks/` | Unified `agent.ps1` runner, public-tree guard, and SVG map generator |
| Hidden console runner | `tools/start_background.ps1` · `tools/hidden_console.ps1` | Prevents console window flashes for all nested native build/test commands |
