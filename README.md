<p align="center">
  <img src=".github/assets/hero.svg" alt="Jarvis: Windows desktop assistant with shared chat, files, editor, terminals, tools and voice" width="880" />
</p>

# Jarvis

A Windows desktop assistant with shared chat, files, editor, terminals, tools and voice. React/TypeScript runs inside Tauri; native Rust services and the Python backend share model configuration, data access and approvals.

- [Surfaces and capabilities](#surfaces-and-capabilities)
- [Start](#start)
- [Models and speech](#models-and-speech)
- [Approvals and boundaries](#approvals-and-boundaries)
- [How it works](#how-it-works)
- [Documentation](#documentation)
- [Development and distribution](#development-and-distribution)
- [Source and integrations](#source-and-integrations)

## Surfaces and capabilities

<p align="center">
  <img src=".github/assets/workspace.svg" alt="Jarvis surfaces: Chat and Voice, Files and Editor, Terminals and Utilities, Models and Providers, Documents and RAG, Integrations and MCP" width="880" />
</p>

- Common cloud/local chat model selection, tool catalogue and approval flow across **Chat** and **Files & Tools**.
- Windows drives and WSL workspaces, live unsaved editor context, interactive AI diff tabs, file attachments and an uploaded document library.
- Explicit embedding/RAG, source citations, source refresh and approved index rebuilds.
- Configured LM Studio, Ollama, managed `llama.cpp`, OpenAI-compatible endpoints and native `rmcp` MCP connections.
- Separate recognition, synthesis-model and speaker settings; engine-specific controls and model resources.
- Owned command process-tree cleanup, utility discovery/execution, archive operations and controlled installation settings.

Model modalities, tools, runtimes and credentials determine what is usable. Installed or downloadable does not imply universal compatibility. Current limitations are documented rather than advertised as completed features.

## Start

1. Keep the checkout in a permanent folder.
2. Launch **START.cmd** — it automatically checks the environment (installing Python packages and speech models quietly on first run), verifies the shipped desktop binary, and opens Jarvis right away. If the binary is missing, it asks whether to rebuild via **BUILD.cmd**.
3. Configure credentials/endpoints in **Settings → Integrations**, then select a model in **Models & Providers** (no console API key prompt blocks startup).
4. Configure speech separately in **Speech & Voice**. The camera is optional and off by default.
5. Run **BUILD.cmd** whenever you want to rebuild the desktop binary from source (`BUILD.cmd --check` for compile-only).

The installer checks Python dependencies and WebView2. Runtime and model downloads require a connection; configured local models can run without a hosted model API. Rust and Node build tools are for development, not normal portable startup. The manifest-selected EXE and Python services are both part of the application.

## Models and speech

<p align="center">
  <img src=".github/assets/models-and-speech.svg" alt="Models, providers and speech: cloud and local chat models share one catalogue while speech recognition, synthesis and speakers stay separate" width="880" />
</p>

- **Models & Providers** selects shared chat defaults and independent autocomplete models; **Integrations** owns connections and OS keyring credentials.
- **Vulkan/GPU execution** is preferred where supported (`llama.cpp`, Supertonic `audio.cpp`); CPU-only engines such as Piper ONNX stay explicitly labelled and opt-in.
- **Speech** keeps recognition (STT), synthesis model (TTS) and speaker selection separate, with global `F4` (microphone), `F7` (pause/resume) and `F9` (stop speech) controls.

See [Models](docs/MODELS.md), [native download contract](docs/MODEL_DOWNLOADS.md) and [Speech](docs/SPEECH.md) for runtime limits and hardware preflight behavior.

## Approvals and boundaries

<p align="center">
  <img src=".github/assets/safety-and-approvals.svg" alt="Jarvis safety boundaries: Explicit Approvals, Path Boundaries, Safe Compaction and Process Cleanup" width="880" />
</p>

- Mutating file operations, shell/utility commands, workspace/terminal RAG imports and MCP tool calls require explicit user approval; models cannot self-approve pending actions.
- Canonical workspace boundaries, read-before-edit checks, protected secret/credential path rules and OS keyring references apply uniformly across cloud and local models.
- Large older tool outputs compact safely in outgoing model context and remain recoverable via `tool_result_read` without losing saved history or replaying side effects.

## How it works

<p align="center">
  <img src=".github/assets/architecture.svg" alt="How Jarvis fits together: START.cmd launches the manifest-selected Tauri desktop host over private stdio to local_mode.desktop_host, coordinating React surfaces, Rust native modules, Python services and local or cloud runtimes" width="880" />
</p>

`START.cmd` → `launch_local.py` → manifest-selected Tauri desktop → private stdio bridge → `local_mode.desktop_host`. See [Architecture](docs/ARCHITECTURE.md) for module ownership, execution invariants and state layout.

## Documentation

- [Documentation index](docs/README.md)
- [Setup and diagnostics](docs/SETUP.md)
- [CLI and environment](docs/CLI.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Models and managed downloads](docs/MODELS.md) · [Speech and voice](docs/SPEECH.md)
- [Open issues and unfinished work](docs/ECOSYSTEM_ROADMAP.md)
- [Localization audit](docs/LOCALIZATION_AUDIT.md)
- [Verified source and portable provenance](docs/VERIFICATION_CURRENT.md)
- [Development and review workflow](docs/DEVELOPMENT.md)
- [Third-party notices](docs/THIRD_PARTY.md)

English is the documentation and source interface language. Russian and future interface translations belong in separate catalogs; remaining runtime translation gaps are tracked in the audit. Do not distribute credentials, private chats, uploaded files or model caches with the repository.

## Development and distribution

See [CONTRIBUTING.md](.github/CONTRIBUTING.md) for the repository map, checks and commit conventions, and [SECURITY.md](.github/SECURITY.md) before sharing diagnostics or publishing a fork. Optional model weights are installed separately; their identities and provenance limits live in [models/manifest.json](models/manifest.json) and [the model guide](models/README.md).

## Source and integrations

Jarvis builds on [Kaizumi](https://github.com/MusayevDoniyor/kaizumi) by Musayev Doniyor (Kaizo), with the recorded base import at [`c7f8925`](https://github.com/MusayevDoniyor/kaizumi/tree/c7f89259868999c92d04b100a82839de1df1846a). The base MIT copyright and license remain in [LICENSE](LICENSE).

The embedded workspace, native workspace services and terminal control CLI adapt [Terax AI](https://github.com/crynta/terax-ai) at [`8294501`](https://github.com/crynta/terax-ai/tree/8294501d08f5e875bd28567ec813f5b86e8f7370), under Apache-2.0. Jarvis supplies its desktop entrypoints, shared Python services, settings, approvals and localization. [Source metadata](apps/desktop/workbench/SOURCE.json), [CLI manifest](tools/integrations/companions.json) and [adaptation notices](docs/third_party/terax/NOTICE.md) record that boundary.

| Integration | Current scope |
| --- | --- |
| Model providers | AI SDK adapters, the shared Google backend, configured local servers and OpenAI-compatible endpoints; see [Integrations](docs/INTEGRATIONS.md) |
| Browser | Chrome extension/token connection and Playwright/CDP automation; see [Browser](docs/BROWSER.md) |
| MCP | Native `rmcp` client for owned stdio servers and Streamable HTTP, with per-tool policies; see [MCP](docs/MCP.md) |
| Local inference and speech | Separately installed runtimes and models, including llama.cpp and audio.cpp; see [Models](docs/MODELS.md) and [Speech](docs/SPEECH.md) |
| Optional remote input | Configured Telegram service |

Dependency locks record library versions. [NOTICE.md](docs/NOTICE.md) and [third-party notices](docs/THIRD_PARTY.md) preserve component attribution; runtime, model and hosted-service terms apply separately. The maintained project is [Personal-Stuffs-johnmart19/jarvis](https://github.com/Personal-Stuffs-johnmart19/jarvis).
