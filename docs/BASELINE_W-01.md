# NeoOS Baseline — W-01

**Status:** Draft baseline from repository inspection; runtime checks not performed in this task.  
**Inspection date:** 2026-10-14  
**Repository:** https://github.com/gw140427-rgb/neoos  
**Branch:** `main` (read-only inspection); this document is proposed on a separate documentation branch.  
**Purpose:** Establish a safe, reviewable starting point before implementation work. This document does not certify a live deployment or a working integrated OS.

## 1. Product tracks observed in the repository

| Track | Evidence in repository | Current documented status | What this baseline does not prove |
|---|---|---|---|
| Browser UI / YangYang AI | `src/`, `index.html`, `package.json`, `README.md` | React/Vite experimental web UI; browser Files and Terminal are simulations; provider calls require valid credentials and available models | Live deployment, successful provider calls, or host/container shell access |
| Podroid Linux | `compose.yaml`, `linux/Dockerfile`, `linux/bridge.py` | Docker Compose Debian container prototype with persistent `neoos-linux-home` volume and resource restrictions | Running correctly on the user's current phone, persistence after restart, or safe public exposure |
| Linux bridge | `linux/bridge.py`, `compose.yaml` | `POST /exec` rejects execution when token is absent/short; requires matching Bearer token when enabled; Compose exposes port internally rather than publishing a host port | Production-grade isolation or safety for arbitrary commands; browser UI is documented as not connected |
| PC Edition | `os/README.md`, `os/build.sh`, `.github/workflows/neoos-pc-iso.yml` | Experimental x86_64 Archiso live ISO using Linux kernel and KDE Plasma | Hardware compatibility, installability, or Android bootability |
| Termux AI Room | `ai-room/` | Separate Android/Termux setup and backup utilities | Safe behavior of every script on the current device without executing dedicated tests |
| Legacy Python CLI | `Neoos.py`, `test_neoos.py` | Small Python command shell and unit tests; not a kernel or complete OS | Current test result in this inspection |
| Installer demo | `installer.py` | Documented as a simulation, not a real installer | Any real disk, account, kernel, or ISO changes |

## 2. Existing verification configuration

The repository's `.github/workflows/ci.yml` configures:
- Python unit tests for Python 3.10–3.13 using `python -m unittest test_neoos -v`.
- Web dependency installation and `npm run build` on Node.js 22.
- Debian container image build, `/health` smoke test, and checks for disabled-by-default / token-protected bridge execution.

These are **configured checks**, not proof that a current run passed. Check the latest GitHub Actions run before using CI as release evidence.

The project scope document also lists follow-up verification items, including a real GitHub Pages deployment, PC ISO workflow result, actual Podroid runtime and home-volume persistence, and separate live AI-provider tests.

## 3. Data and safety invariants

1. Do not delete, reset, or replace existing user data, Docker volumes, Termux files, AI Room backups, credentials, or generated ISO output as part of routine cleanup.
2. Do not modify `main` directly for this baseline task; use a reviewable branch and pull request.
3. Do not expose the Linux bridge or arbitrary shell execution to the public internet.
4. Keep the browser terminal/file demos explicitly labeled as simulations until an authenticated, tested integration exists.
5. Do not place API keys, bridge tokens, or other secrets in source control, logs, URLs, screenshots, or this document.
6. Treat a plan, code review, build, CI test, runtime test, and deployment as different evidence levels.

## 4. Unknowns requiring explicit verification

| ID | Question | Safe verification | Status |
|---|---|---|---|
| W-01-A | Does the latest CI run pass on the current default branch? | Inspect latest Actions run and individual job results | Not checked in this task |
| W-01-B | Is GitHub Pages currently deployed and serving the expected build? | Inspect Pages deployment workflow and open the published site | Not checked in this task |
| W-01-C | Does the container start on the user's actual Podroid/Alpine environment? | Run health check and inspect container logs without deleting/recreating volumes | Not checked in this task |
| W-01-D | Does `neoos-linux-home` persist through a controlled container restart? | Write a harmless test marker in the mounted home, restart container, verify marker, then remove only that marker | Not checked in this task |
| W-01-E | Do Gemini/OpenRouter/Groq/Hugging Face requests work with a valid key and supported model? | One provider at a time; redact credentials and record status/error class | Not checked in this task |
| W-01-F | Is a browser-to-container integration needed now? | Decide requirements and trust boundary before adding any UI path to command execution | Decision pending |

## 5. Next implementation gate

Do not start broad refactoring yet. First inspect current CI and deployment evidence, then test the Podroid container and volume with non-destructive checks. Only after that should a narrowly scoped issue be selected.

**Acceptance criteria for W-01:**
- [x] Product tracks and relevant repository files identified from repository content.
- [x] Documented implementation is distinguished from proposed/unverified behavior.
- [x] No application code, secrets, or user data changed by this document.
- [ ] Latest CI and deployment results checked.
- [ ] Actual Podroid container health and persistent-home behavior verified.
- [ ] A next task is chosen based on observed evidence.

## 6. Source files reviewed

- [README.md](../README.md)
- [Architecture map](ARCHITECTURE.md)
- [Project scope and verification checklist](PROJECT_SCOPE.md)
- [Compose configuration](../compose.yaml)
- [Linux bridge](../linux/bridge.py)
- [CI workflow](../.github/workflows/ci.yml)

---
This is a repository baseline note, not a security audit, test report, or deployment confirmation.
