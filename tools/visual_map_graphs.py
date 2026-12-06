"""Diagram relationships for Jarvis. docs/MAPS.md owns the longer lookup tables."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Node:
    key: str
    label: str
    paths: tuple[str, ...] = ()


def node(key: str, label: str, *paths: str) -> Node:
    return Node(key, label, paths)


@dataclass(frozen=True)
class Graph:
    columns: tuple[tuple[Node, ...], ...]
    edges: tuple[tuple[str, str, str], ...]
    widths: tuple[int, ...] = ()


GRAPHS = {
    "hero": Graph(
        (
            (
                node("start", "Launch & setup", "START.cmd"),
                node("build", "Build from source", "BUILD.cmd"),
            ),
            (node("desktop", "Tauri desktop host", "apps/desktop/", "desktop-bin/"),),
            (
                node("services", "Python assistant", "backend/local_mode/", "backend/actions/"),
                node("runtimes", "Models & speech", "Cloud · llama.cpp", "Whisper · Supertonic"),
            ),
        ),
        (
            ("start", "desktop", "launches"),
            ("build", "desktop", "compiles"),
            ("desktop", "services", "private stdio"),
            ("desktop", "runtimes", "routes"),
        ),
        (185, 195, 200),
    ),
    "repository-map": Graph(
        (
            (
                node("entry", "Root entrypoints", "START.cmd · BUILD.cmd", "README.md"),
            ),
            (
                node("apps", "Desktop app", "apps/"),
                node("backend", "Python backend", "backend/"),
                node("config", "Config templates", "config/"),
                node("bin", "Shipped binaries", "desktop-bin/"),
                node("docs", "Documentation", "docs/"),
                node("tests", "Tests & QA", "tests/"),
                node("tools", "Setup, build & CI", "tools/"),
            ),
            (
                node("runtime", "Running assistant", "Tauri UI + stdio"),
                node("quality", "Verified release", "tools/checks/agent.ps1"),
            ),
        ),
        (
            ("entry", "apps", ""),
            ("entry", "backend", ""),
            ("entry", "config", ""),
            ("entry", "bin", "launches"),
            ("entry", "docs", ""),
            ("entry", "tests", ""),
            ("entry", "tools", "runs"),
            ("apps", "runtime", "UI"),
            ("backend", "runtime", "services"),
            ("config", "runtime", "config"),
            ("bin", "runtime", "EXE"),
            ("docs", "quality", "docs"),
            ("tests", "quality", "tests"),
            ("tools", "quality", "builds"),
        ),
        (195, 180, 205),
    ),
    "workspace": Graph(
        (
            (node("shell", "Jarvis desktop UI", "apps/desktop/src/", "apps/desktop/workbench/"),),
            (
                node("chat", "Chat & Voice", "Streaming · F4/F7/F9"),
                node("files", "Files & Editor", "Windows · WSL · AI diffs"),
                node("term", "Terminals & Utilities", "Ghostty PTY · terax-cli"),
                node("rag", "Documents & RAG", "Uploads · citations"),
                node("mcp", "Integrations & MCP", "rmcp · browser · keys"),
            ),
            (node("shared", "Shared state & policy", "One model catalogue", "One approval queue"),),
        ),
        (
            ("shell", "chat", ""),
            ("shell", "files", ""),
            ("shell", "term", "hosts"),
            ("shell", "rag", ""),
            ("shell", "mcp", ""),
            ("chat", "shared", "uses"),
            ("files", "shared", "edits"),
            ("term", "shared", "runs"),
            ("rag", "shared", "indexes"),
            ("mcp", "shared", "connects"),
        ),
        (215, 215, 195),
    ),
    "architecture": Graph(
        (
            (node("launcher", "Windows launcher", "START.cmd", "local_mode/launch.py"),),
            (
                node("tauri", "Tauri native host", "desktop-bin/manifest.json", "apps/desktop/src-tauri/"),
                node("frontend", "React & Workbench", "apps/desktop/src/", "apps/desktop/workbench/"),
            ),
            (
                node("core", "Rust native core", "workbench-core/", "PTY · MCP · downloads"),
                node("python", "Python stdio host", "backend/local_mode/", "desktop_host.py"),
            ),
        ),
        (
            ("launcher", "tauri", "starts"),
            ("launcher", "frontend", "loads"),
            ("tauri", "core", "native IPC"),
            ("frontend", "python", "stdio RPC"),
        ),
        (195, 215, 195),
    ),
    "models-and-speech": Graph(
        (
            (
                node("cloud", "Cloud providers", "Google · OpenAI · xAI", "Anthropic · Groq"),
                node("local", "Local runtimes", "llama.cpp (Vulkan/CPU)", "LM Studio · Ollama"),
                node("stt", "Speech input (STT)", "Vosk · Whisper", "OpenAI · Groq"),
                node("tts", "Speech output (TTS)", "Supertonic · Qwen3", "Piper · Silero · Gemini"),
            ),
            (
                node("chatcat", "Model routing", "backend/local_mode/", "models.py · managed_chat"),
                node("speechcat", "Voice pipeline", "backend/local_mode/", "voice.py · tts_controls"),
            ),
            (
                node("chatui", "Models & Providers", "Chat & autocomplete", "OS keyring keys"),
                node("voiceui", "Speech & Voice", "Separate STT/TTS", "F4/F7/F9 hotkeys"),
            ),
        ),
        (
            ("cloud", "chatcat", "API"),
            ("local", "chatcat", "local"),
            ("stt", "speechcat", "STT"),
            ("tts", "speechcat", "TTS"),
            ("chatcat", "chatui", "exposes"),
            ("speechcat", "voiceui", "controls"),
        ),
        (205, 215, 190),
    ),
    "safety-and-approvals": Graph(
        (
            (
                node("calls", "Model & tool calls", "File edits · shell · MCP", "RAG imports · browser"),
                node("untrusted", "Untrusted content", "Web pages · files · stdout"),
            ),
            (
                node("guard", "Policy & approvals", "local_mode/safety.py", "agent/task_approval.py"),
                node("paths", "Path & secret guards", "local_mode/file_policy.py", "OS keyring references"),
            ),
            (
                node("approve", "Explicit user confirm", "No model self-approval", "TTL & burst limits"),
                node("cleanup", "Owned process trees", "Safe compaction", "tool_result_read"),
            ),
        ),
        (
            ("calls", "guard", "queues"),
            ("untrusted", "paths", "blocked"),
            ("guard", "approve", "requires"),
            ("paths", "cleanup", "enforces"),
        ),
        (205, 210, 195),
    ),
    "apps-desktop": Graph(
        (
            (
                node("shell", "Jarvis shell UI", "apps/desktop/src/", "Settings · i18n · IPC"),
                node("wb", "Embedded workbench", "desktop/workbench/src/", "Editor · Terminal · Agents"),
            ),
            (node("vite", "Vite 8 + TypeScript", "desktop/vite.config.ts", "apps/desktop/dist/"),),
            (
                node("tauri", "Tauri host binary", "desktop/src-tauri/src/", "Windows · tray · bridge"),
                node("core", "Workbench Rust core", "src-tauri/workbench-core/", "FS · PTY · rmcp · archive"),
            ),
        ),
        (
            ("shell", "vite", "bundles"),
            ("wb", "vite", "bundles"),
            ("vite", "tauri", "embeds"),
            ("vite", "core", "invokes"),
        ),
        (205, 190, 210),
    ),
    "backend-services": Graph(
        (
            (node("host", "Desktop stdio host", "backend/local_mode/", "desktop_host · services"),),
            (
                node("agent", "Agent orchestration", "backend/agent/", "planner · executor · queue"),
                node("actions", "53 action tools", "backend/actions/", "files · cmd · browser"),
                node("memory", "Memory & state", "backend/memory/", "memory_manager.py"),
                node("vision", "Vision & OCR", "backend/vision/", "camera · OCR · privacy"),
            ),
            (node("data", "Local data & logs", "data/ · OS keyring", "documents · RAG"),),
        ),
        (
            ("host", "agent", "dispatches"),
            ("host", "actions", "registers"),
            ("host", "memory", "persists"),
            ("host", "vision", "opt-in"),
            ("agent", "data", "records"),
            ("actions", "data", "I/O"),
            ("memory", "data", "stores"),
            ("vision", "data", "events"),
        ),
        (205, 210, 180),
    ),
    "config-and-binaries": Graph(
        (
            (
                node("templates", "Config templates", "config/*.example.json", "guardian · smart_home"),
                node("secrets", "Credentials", "OS keyring", "Settings -> Integrations"),
            ),
            (
                node("manifest", "Binary manifest", "desktop-bin/manifest.json", "SHA-256 selection"),
                node("companions", "Terminal companion", "companions/terax/", "terax-cli.exe"),
            ),
            (node("portable", "Portable launch", "START.cmd", "jarvis-desktop-<hash>.exe"),),
        ),
        (
            ("templates", "manifest", "config"),
            ("secrets", "manifest", "private"),
            ("manifest", "portable", "verifies"),
            ("companions", "portable", "pairs"),
        ),
        (195, 205, 210),
    ),
    "docs-map": Graph(
        (
            (node("index", "Docs & maps hub", "docs/README.md", "docs/MAPS.md"),),
            (
                node("core", "Setup & architecture", "SETUP.md · CLI.md", "ARCHITECTURE.md"),
                node("caps", "Models, speech & tools", "MODELS · SPEECH · RAG", "MCP.md · BROWSER.md"),
                node("dev", "Development & audits", "DEVELOPMENT · AGENTS", "LOCALIZATION_AUDIT.md"),
                node("gov", "Verification & notices", "VERIFICATION_CURRENT", "NOTICE · THIRD_PARTY"),
            ),
            (node("roadmap", "Release boundaries", "ECOSYSTEM_ROADMAP.md", "docs/third_party/terax/"),),
        ),
        (
            ("index", "core", "start"),
            ("index", "caps", "guides"),
            ("index", "dev", "dev"),
            ("index", "gov", "credits"),
            ("core", "roadmap", "tracks"),
            ("caps", "roadmap", "limits"),
            ("dev", "roadmap", "checks"),
            ("gov", "roadmap", "proves"),
        ),
        (180, 215, 205),
    ),
    "tests-suite": Graph(
        (
            (
                node("agent", "Agent & UI contracts", "tests/agent/", "Node/Vitest offline"),
                node("python", "Python service tests", "tests/python/", "pytest backend suite"),
                node("desktop", "Desktop WebView2 QA", "tests/desktop/", "stdio · locale · layout"),
                node("fixtures", "Synthetic fixtures", "tests/fixtures/", "mcp_server.py"),
            ),
            (node("runner", "Unified test runner", "tools/checks/agent.ps1", "Hidden worker"),),
            (node("logs", "Verification logs", ".cache/verification/", "VERIFICATION_CURRENT"),),
        ),
        (
            ("agent", "runner", "default"),
            ("python", "runner", "pytest"),
            ("desktop", "runner", "-UI"),
            ("fixtures", "runner", "mocks"),
            ("runner", "logs", "records"),
        ),
        (200, 195, 200),
    ),
    "tools-pipeline": Graph(
        (
            (
                node("setup", "Environment setup", "tools/setup_local.ps1", "setup/ · requirements/"),
                node("build", "Desktop & companions", "tools/build_desktop.ps1", "tools/integrations/"),
                node("checks", "Checks, CI & audits", "tools/checks/ · ci/", "tools/benchmarks/"),
            ),
            (node("worker", "Hidden console runner", "start_background.ps1", "hidden_console.ps1"),),
            (
                node("venv", "Ready Python venv", ".venv/ · speech models"),
                node("release", "Verified portable", "desktop-bin/manifest", "Public tree check"),
            ),
        ),
        (
            ("setup", "worker", "setup"),
            ("build", "worker", "builds"),
            ("checks", "worker", "checks"),
            ("worker", "venv", "prepares"),
            ("worker", "release", "publishes"),
        ),
        (205, 205, 195),
    ),
}
