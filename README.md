# NeoOS Lab

NeoOS Lab is a small open-source project with three deliberately separate tracks: a browser demo, a Podroid/Docker Linux container, and an experimental PC Linux live ISO. They are not one integrated operating system yet.

## Choose a track

| Track | Folder / entry | What it really is | Status |
|---|---|---|---|
| Browser UI and YangYang AI | `src/`, `index.html` | React/Vite website; demo files/terminal run in the browser, AI calls provider APIs | Experimental |
| Podroid Linux container | `compose.yaml`, `linux/` | Docker container running Debian on a Podroid/Alpine host | Container prototype |
| UserLAnd Android app | `userland/` | Debian userspace inside the UserLAnd app; no Termux, Podroid, or Docker required | Experimental local integration |
| NeoOS PC Edition | `os/` | Archiso-based x86_64 live ISO with Linux kernel and KDE Plasma | Experimental live ISO |
| Termux AI Room | `ai-room/` | Separate Android/Termux setup and backup scripts for AI tools | Utility scripts |
| Python CLI | `Neoos.py`, `test_neoos.py` | A small Python command shell, not a kernel or complete operating system | Legacy CLI |

## 1. Browser UI

The Vercel site is a project dashboard and demo, not a browser-based real OS. A GitHub Pages fallback workflow is also included; it builds the site under the repository path `/neoos/` and deploys only from `main`. It is not considered live until the Pages deployment succeeds.

- The Files demo and Terminal demo use browser JavaScript and `localStorage`; they do not read or execute commands in the Debian container.
- Notes and UI preferences are stored in browser `localStorage`.
- YangYang AI can send requests directly from the browser to Gemini, OpenRouter, Groq, or Hugging Face. A provider key and an available model are required; provider options in the UI do not guarantee a successful live request.
- Conversation history is stored in browser `localStorage`. API keys should never be committed to Git.

## 2. Local NeoOS panel + real Debian terminal (Podroid + Docker)

This path connects the NeoOS React interface to a real Debian container. The web panel is served locally; terminal commands run inside the unprivileged `neoos` container user, not in browser JavaScript and not on the Android host.

```text
Phone browser (http://127.0.0.1:8080)
└── neoos-web (static UI + same-origin API proxy)
    └── private Compose network
        └── neoos-linux (Debian Bash + bridge)
```

From the repository folder on a Podroid host with Docker Compose:

```sh
# Generate a strong token. This appends only when .env has no token line; it never overwrites .env.
if [ -f .env ] && grep -q '^NEOOS_BRIDGE_TOKEN=' .env; then
  echo "NEOOS_BRIDGE_TOKEN already exists; keep your current .env and verify the value is at least 32 characters."
else
  printf '\nNEOOS_BRIDGE_TOKEN=%s\n' "$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')" >> .env
fi
docker compose up -d --build
docker compose ps
```

Open `http://127.0.0.1:8080` in the browser on the same device, open **Terminal**, and try `cat /etc/os-release`, `pwd`, or `uname -a`. If the bridge token is absent or too short, the UI reports that command execution is disabled.

The web port is deliberately bound to `127.0.0.1`; do not change it to a public/LAN binding without adding proper authentication and a security review. The Debian container has a read-only root filesystem, persistent `/home/neoos` volume, CPU/memory/process limits, dropped Linux capabilities, and `no-new-privileges`. Commands can still change or delete files in the persistent container home, so treat the terminal as a real shell.

The deployed static Vercel/GitHub Pages site cannot reach this private container. Use the local panel URL above for real Linux; the hosted site remains a UI/demo until a separately secured remote backend is deliberately deployed.

## 3. Android app route: UserLAnd (no Termux / Podroid / Docker)

This experimental route runs inside a UserLAnd Debian/Ubuntu session. It starts the existing NeoOS web panel and the Linux command bridge as ordinary user processes; it does not require Docker or Podroid. It is not a separate Android kernel or a full virtual machine. Commands run with the permissions of the UserLAnd session user, so the terminal is real and can modify files that user can access.

1. Install UserLAnd from its official site: https://userland.tech/
2. Create and open a Debian session in UserLAnd.
3. In that session's terminal, install Git if needed, then clone this branch:
   ```sh
   apt-get update && apt-get install -y git
   git clone -b neoos/userland-no-termux-20261013 https://github.com/gw140427-rgb/neoos.git neoos-userland
   cd neoos-userland
   sh userland/install.sh
   sh userland/start.sh
   ```
   If your UserLAnd session is not root, use its available sudo mechanism for the package-install command.
4. In the Android browser on the same phone, open `http://127.0.0.1:8080`, then choose **Terminal**. Verify with `pwd`, `uname -a`, and `cat /etc/os-release`.

The launcher binds the panel and bridge to `127.0.0.1` and creates a temporary random bridge token each time it starts. Keep the UserLAnd session running while using the panel; press Ctrl+C in that session to stop it. The installer requires Node.js 20.19+ or 22.12+ because the current Vite toolchain needs a recent Node runtime. If the distribution's package repositories provide an older Node.js, the installer stops instead of silently running an unsupported version.

This path is an experimental integration and has not been verified on your particular phone yet. UserLAnd's background/session lifecycle may stop the servers, and this does not make the phone a public VPS. Do not expose these ports to the network.

## 4. NeoOS PC Edition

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
