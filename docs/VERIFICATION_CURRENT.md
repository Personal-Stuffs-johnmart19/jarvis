# Verification and release boundaries

Updated 2026-12-06. Evidence applies to the named source, artifact and exercised paths. See [Development](DEVELOPMENT.md) for focused checks and [the roadmap](ECOSYSTEM_ROADMAP.md) for remaining work.

## Selected Windows portable

- Build source: `2afe5ed4fc2eab657f277d5316ff0e8df2daa45d`; `apps/desktop/` tree: `a429cbccd7000fa0106bb2beadc71b00d3d936a7`.
- Portable: `jarvis-desktop-d37eea32a291082266f9d8435e249cdf550d65cf2dc68d6f1f1c0070fadcf1c1.exe` (28,258,816 bytes; PE `CompanyName`: `johnmart19`, `ProductName`: `Jarvis`).
- SHA-256: `d37eea32a291082266f9d8435e249cdf550d65cf2dc68d6f1f1c0070fadcf1c1`.
- One optimized build completed in 320.2 seconds (`./tools/checks/agent.ps1 -Build`). Subsequent release-document changes do not change embedded application inputs.
- The manifest selects the latest portable and retires obsolete root `jarvis-desktop-786b188537ea87b44e90c09639a2bdb9edd313d23c1ac16eab389224a26caae6.exe`. The required terminal companion remains `desktop-bin/companions/terax/2e2471fb833e097d/terax-cli.exe`, SHA-256 `2e2471fb833e097d0edd8f0dc525f1dcd02ed0dc3254110acbbb5a871bd8ed51`, with its upstream notices. Python packages, engines and model weights remain separate.

## Dependency-refresh and PR integration verification

- **Merged / integrated PRs**:
  - `#15` (`4a238b6`): `actions/setup-node` `7.1.0` → `7.2.0` across GitHub Actions workflows (GitHub CI passed).
  - `#11` (`690ad19`) & `#16` (`80b0b48`): `winrt-windows-media-ocr` and 35 `python-compatible` requirement/lock updates (GitHub `services` and `public-tree` CI passed).
  - `#9` (`c9f6671`): `zip` `=9.5.1` → `=9.7.0` in `apps/desktop/src-tauri/workbench-core/Cargo.toml` with updated `apps/desktop/src-tauri/Cargo.lock`.
  - `#17` (`13e9229`): 36 `compatible-npm` updates in `apps/desktop` with `overrides: { cross-spawn: '>=7.1.1' }` in `apps/desktop/pnpm-workspace.yaml` resolving GHSA-ghv9-86vm-4v8m, GHSA-m6qr-m48x-3xhh, and GHSA-w3gc-668g-rf8f.
- **Desktop frontend & agent contracts**: `./tools/checks/agent.ps1 -Build` passed (`agent-unit` 462/462 in 28.1s, `tsc --noEmit` in 3.3s, Vite production build in 3.3s, optimized Rust portable build in 671.5s). `pnpm --dir apps/desktop install --frozen-lockfile --ignore-scripts` and `pnpm --dir apps/desktop audit --audit-level moderate` passed with 0 vulnerabilities.
- **Native Rust host & workbench-core**: `cargo metadata --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu` passed; `jarvis-workbench-core` `archives` tests passed (6/6) and `jarvis-desktop` tests passed (22/22, 0 warnings) against `zip v9.7.0`.
- **Tree hygiene**: `tools/ci/check-public-tree.mjs` (1,447 tracked paths checked) and `git diff --check` passed.

## Limits

This dependency-refresh build ran offline agent unit tests, TypeScript, Vite build, `pnpm audit`, locked Cargo metadata, Rust `archives` and `jarvis-desktop` tests, and the full optimized Windows portable build; bundled WebView2 UI QA (`tests/desktop/qa_services.py --bundled-assets`) was not re-run in this fresh clone because no local Python QA virtual environment was provisioned (it last passed end-to-end at `81d7f36`). No real cloud model API calls, live providers, personal Chrome/media/microphone operations, or OCR hardware runs were used. Configured integrations and downloaded model weights remain separate; [Speech](SPEECH.md) owns CPU/Vulkan and model-asset limits.

Synchronous network cancellation remains cooperative; remote MCP cancellation does not promise rollback. URL validation does not pin transport DNS/proxy destinations, and filesystem mutations are not a complete capability sandbox. Other operating systems require separate native GUI/lifecycle verification. Keep private credentials, chats, models and user data outside the public tree; follow [Security](../SECURITY.md).
