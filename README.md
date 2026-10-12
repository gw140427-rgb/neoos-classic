# NeoOS Lab

NeoOS Lab is a small open-source project with three deliberately separate tracks: a browser demo, a Podroid/Docker Linux container, and an experimental PC Linux live ISO. They are not one integrated operating system yet.

## Choose a track

| Track | Folder / entry | What it really is | Status |
|---|---|---|---|
| Browser UI and YangYang AI | `src/`, `index.html` | React/Vite website; demo files/terminal run in the browser, AI calls provider APIs | Experimental |
| Podroid Linux container | `compose.yaml`, `linux/` | Docker container running Debian on a Podroid/Alpine host | Container prototype |
| NeoOS PC Edition | `os/` | Archiso-based x86_64 live ISO with Linux kernel and KDE Plasma | Experimental live ISO |
| Termux AI Room | `ai-room/` | Separate Android/Termux setup and backup scripts for AI tools | Utility scripts |
| Python CLI | `Neoos.py`, `test_neoos.py` | A small Python command shell, not a kernel or complete operating system | Legacy CLI |

## 1. Browser UI

The Vercel site is a project dashboard and demo, not a browser-based real OS. A GitHub Pages fallback workflow is also included; it builds the site under the repository path `/neoos/` and deploys only from `main`. It is not considered live until the Pages deployment succeeds.

- The Files demo and Terminal demo use browser JavaScript and `localStorage`; they do not read or execute commands in the Debian container.
- Notes and UI preferences are stored in browser `localStorage`.
- YangYang AI can send requests directly from the browser to Gemini, OpenRouter, Groq, or Hugging Face. A provider key and an available model are required; provider options in the UI do not guarantee a successful live request.
- Conversation history is stored in browser `localStorage`. API keys should never be committed to Git.

## 2. Podroid + Docker Debian container

Expected layout:

```text
Podroid / Alpine Linux
└── Docker Compose
    └── neoos-linux (Debian)
```

Run on a Podroid host with Docker Compose installed:

```sh
git clone https://github.com/gw140427-rgb/neoos.git
cd neoos
docker compose up -d --build
docker compose ps
docker exec -it neoos-linux /bin/bash
```

The container has a read-only root filesystem, a persistent home volume, resource limits, dropped Linux capabilities, and `no-new-privileges`.

**Security:** `linux/bridge.py` has a command-execution endpoint, but command execution is disabled by default. It requires a `NEOOS_BRIDGE_TOKEN` of at least 32 characters and a matching `Authorization: Bearer ...` header. Do not expose this bridge to the public internet. The current browser UI is not connected to this API.

## 3. NeoOS PC Edition

`os/` is the canonical PC Linux experiment. It uses Archiso to build an x86_64 live ISO with the Linux kernel and KDE Plasma. It is not a new kernel, not an Android boot image, and not yet a proven installable distribution.

- Build guide: [os/README.md](os/README.md)
- Build workflow: [NeoOS PC ISO Actions](https://github.com/gw140427-rgb/neoos/actions/workflows/neoos-pc-iso.yml)
- Test the generated ISO in a virtual machine first. Do not overwrite a real disk or phone boot partition.

The older `boot/` directory now holds an archived GRUB experiment and is not part of the canonical build path.

## Development checks

The main CI workflow runs Python unit tests, builds the Vite website, and builds/smoke-tests the Debian container image.

Local commands:

```sh
python3 -m unittest test_neoos -v
npm install --no-audit --no-fund
npm run build
docker build ./linux --file linux/Dockerfile --tag neoos-linux:local
```

A successful build is not proof of a working PC ISO on all hardware or a successful request to every AI provider. Those need separate, recorded tests.

## Project scope and decisions

- [Architecture and file map](docs/ARCHITECTURE.md)
- [Scope, risks, and verification checklist](docs/PROJECT_SCOPE.md)

The project favors a small number of verifiable features over a long list of untested integrations. Legacy code is reviewed before removal; user data and generated ISO output must not be deleted as part of routine cleanup.

## License

MIT License — see [LICENSE](LICENSE).
