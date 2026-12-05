# Verification and release boundaries

Updated 2026-12-06. Evidence applies to the named source, artifact and exercised paths. See [Development](DEVELOPMENT.md) for focused checks and [the roadmap](ECOSYSTEM_ROADMAP.md) for remaining work.

## Selected Windows portable

- Build source: `3f83081a8a717767da5b48a7c6650211fdefc67f`; `apps/desktop/` tree: `8481960a46d2ce59b112c6d2fbd4bbedbca8c4dc`.
- Portable: `jarvis-desktop-653944c94e023da557a50c5dbe1208bf4657143a526cae66436b5143dbc8a498.exe` (28,351,488 bytes; PE `CompanyName`: `johnmart19`, `ProductName`: `Jarvis`).
- SHA-256: `653944c94e023da557a50c5dbe1208bf4657143a526cae66436b5143dbc8a498`.
- One optimized build completed in 601.0 seconds (`./tools/checks/agent.ps1 -Build`). Subsequent release-document changes do not change embedded application inputs.
- The manifest selects the latest portable and retires obsolete root `jarvis-desktop-d37eea32a291082266f9d8435e249cdf550d65cf2dc68d6f1f1c0070fadcf1c1.exe`. The required terminal companion remains `desktop-bin/companions/terax/2e2471fb833e097d/terax-cli.exe`, SHA-256 `2e2471fb833e097d0edd8f0dc525f1dcd02ed0dc3254110acbbb5a871bd8ed51`, with its upstream notices. Python packages, engines and model weights remain separate.

## Dependency-refresh and PR integration verification

- **Merged / integrated PRs (batch 2, #18–#22)**:
  - `#20` (`2233137`) & `#22` (`655cf96`): `google-genai` `2.32.0` → `3.6.1` and `cryptography` `50.0.2` → `51.0.0` (GitHub `services` and `public-tree` CI passed; squash-merged).
  - `#18` (`b5501eb`): `@babel/parser` `8.1.2` → `8.1.5` in `tools/dev` with `pnpm-workspace.yaml` overrides updated (`minimatch >=11.0.8`, `fast-xml-parser >=5.12.1`), passing `pnpm --dir tools/dev audit --audit-level moderate` (0 vulnerabilities) and 13/13 localization/branding audit tests.
  - `#19` & `#21` (`3f83081`): 16 `rust-compatible` crate updates (including `rmcp 3.12.1` with `process-wrap` bumped `10` → `11` in `workbench-core/Cargo.toml` to resolve the dual-version trait collision in `mcp_client/runtime.rs`) and `notify` `8.2.0` → `9.0.0`.
- **Desktop frontend & agent contracts**: `./tools/checks/agent.ps1 -Build` passed (`agent-unit` in 33.9s, `tsc --noEmit` in 3.5s, Vite production build and optimized Rust portable build in 601.0s).
- **Native Rust host & workbench-core**: `cargo metadata --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu` passed; `jarvis-desktop` tests passed (22/22); `jarvis-workbench-core` tests passed for `fs::watch` (38/38 against `notify 9.0.0`), `archives` (6/6), and `mcp_client` (28/28 against `rmcp 3.12.1` + `process-wrap 11`).
- **Tree hygiene**: `tools/ci/check-public-tree.mjs` and `git diff --check` passed.

## Limits

This dependency-refresh build ran offline agent unit tests, TypeScript, Vite build, `pnpm audit`, locked Cargo metadata, Rust `jarvis-desktop` + `workbench-core` (`fs::watch`, `archives`, `mcp_client`) tests, and the full optimized Windows portable build; bundled WebView2 UI QA (`tests/desktop/qa_services.py --bundled-assets`) was not re-run in this fresh clone because no local Python QA virtual environment was provisioned (it last passed end-to-end at `81d7f36`). No real cloud model API calls, live providers, personal Chrome/media/microphone operations, or OCR hardware runs were used. Configured integrations and downloaded model weights remain separate; [Speech](SPEECH.md) owns CPU/Vulkan and model-asset limits.

Synchronous network cancellation remains cooperative; remote MCP cancellation does not promise rollback. URL validation does not pin transport DNS/proxy destinations, and filesystem mutations are not a complete capability sandbox. Other operating systems require separate native GUI/lifecycle verification. Keep private credentials, chats, models and user data outside the public tree; follow [Security](../SECURITY.md).
