# NeoOS architecture and file map

This is a working map of the repository, not a claim that every component is production-ready.

## Main product tracks

- **Website:** `index.html`, `src/`, `package.json`, `vite.config.js`, `vercel.json`. The GitHub Pages fallback build uses `/neoos/` as its base path.
  - React/Vite browser UI.
  - Browser file/terminal screens are simulations. They do not execute commands on the host.
  - YangYang AI sends browser-to-provider API requests; each provider/model requires separate validation.
- **Podroid container:** `compose.yaml`, `linux/Dockerfile`, `linux/bridge.py`.
  - Debian container running under Docker on the Podroid host.
  - Bridge command execution is disabled unless a strong bearer token is configured.
- **PC Linux live ISO:** `os/README.md`, `os/build.sh`, `.github/workflows/neoos-pc-iso.yml`.
  - Canonical PC ISO build path. x86_64 Archiso live ISO prototype.
  - Build script must preserve pre-existing files under `out/`.
- **Termux AI Room:** `ai-room/`.
  - Independent Android/Termux utility scripts. Avoid changing backup/install behavior without dedicated tests.

## Legacy and prototype files

- `Neoos.py`, `test_neoos.py`: Python CLI and its tests. Keep until callers and tests are reviewed.
- `installer.py`: terminal installer **simulation**, not a real disk installer. It must not claim to install a kernel, create accounts, or write an ISO.
- `boot/README.md` and `boot/legacy-grub.cfg`: archived boot-image experiment; not used by the canonical PC ISO workflow.
- `scripts/termux_ubuntu_install.sh`: optional Termux/proot Ubuntu installer; it modifies the user's Termux environment and must remain opt-in.
- `scripts/setup-neoos-super-mcp.sh`: optional setup script for a separate MCP project.

## CI responsibilities

`.github/workflows/ci.yml` is the normal PR/main validation workflow:
1. Python unit tests on supported CI Python versions.
2. Vite website production build.
3. Linux container build, health endpoint smoke test, and check that unauthenticated command execution is disabled.

`.github/workflows/neoos-pc-iso.yml` builds the PC ISO separately because it is slower and uses a privileged build container. `.github/workflows/pages.yml` validates the static site on PRs and deploys it to GitHub Pages only from `main`; a PR build does not publish the site.

Removed from the active workflow set during cleanup:
- Duplicate Python test workflow.
- Duplicate website build workflow.
- Stale root Docker build workflow that referenced missing `server.py`.
- Old keep-alive workflow targeting an obsolete Render URL.
- A manual workflow that exposed a writable shell through a public Cloudflare tunnel.

## Safe cleanup policy

1. Inventory references and runtime use before removing a file.
2. Keep user data, credentials, local volumes, and generated ISO files out of source cleanup.
3. Delete only clearly obsolete code with a recorded reason.
4. Mark browser simulations and untested provider connections accurately.
5. Require CI or a reproducible manual test before calling a feature verified.
