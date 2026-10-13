# NeoOS Installation and Recovery Guide

NeoOS currently has separate experimental tracks. Installing one does not install the others. This guide reflects the repository configuration inspected for this change; it is not a claim that every track has been tested on physical hardware.

## Before you start

- Run `git status --short` and preserve any local changes before switching branches or updating files.
- Keep backups outside the Git checkout. Never commit API keys, `.env` files, tokens, browser profiles, AI-agent state, Docker volume contents, or generated ISO files.
- Do not use destructive cleanup as a first troubleshooting step. Protect the Docker home volume, browser storage, Termux files, and `out/` ISO artifacts.
- Installation and build steps use network bandwidth and disk space. Do not configure paid AI APIs or billing unless you intentionally choose to.

## Browser demo

The React/Vite app is a browser demo, not a Linux shell or a complete operating system. Demo files, notes, preferences, and chat history use browser-side storage; clearing site data can remove them.

On a development machine with Node.js and npm:

```sh
git clone https://github.com/gw140427-rgb/neoos.git
cd neoos
npm install --no-audit --no-fund
npm run dev
```

Production-build check: `npm run build`. A successful web build does not prove that an AI provider request works. Providers may require an eligible account, a valid key, an available model, and may have usage limits or charges. Never commit provider keys.

## Podroid host + Docker Compose + Debian

Run on the Podroid/Alpine host with Docker Engine and the Compose plugin, not inside the Debian container:

```sh
git clone https://github.com/gw140427-rgb/neoos.git
cd neoos
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 linux
docker exec -it neoos-linux /bin/bash
```

Compose stores the container user's home at `/home/neoos` in the named volume `neoos-linux-home`. The container root filesystem is read-only and port 8081 is not published to the host. The bridge command endpoint is disabled by default; do not expose it publicly.

For diagnostics, check `docker compose ps`, `docker compose logs --tail=100 linux`, and the container health status. If the image needs rebuilding, preserve important files from `/home/neoos` first, then run `docker compose up -d --build`. Rebuilding the image does not require deleting the named volume.

### Back up the container home

Run on the host while the container still exists:

```sh
BACKUP_DIR="$HOME/neoos-backups"
STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"
docker cp neoos-linux:/home/neoos "$BACKUP_DIR/neoos-home-$STAMP"
```

Keep this copy outside the repository. It may contain private files. Check that the destination contains the expected data. This copies the home directory; it is not a full container image. The repository does not currently provide a verified one-command volume restore. Before restoring, stop the service, make another copy of current data, inspect the backup, and restore only intended files.

## NeoOS PC Edition ISO

The PC Edition is an experimental x86_64 Archiso live ISO, not an Android boot image or a verified disk installer. `os/build.sh` uses `pacman`, an Archiso profile containing `packages.x86_64`, and runs `pacman -Syu --noconfirm archiso`, which can update packages on the build host. Use an x86_64 Arch Linux environment for local builds; do not assume this path works in ARM64 Termux/proot or Debian/Ubuntu.

- Build workflow: [NeoOS PC ISO Actions](https://github.com/gw140427-rgb/neoos/actions/workflows/neoos-pc-iso.yml)
- Local build command on a suitable Arch host: `bash os/build.sh`
- Output directory: `out/`
- GitHub Actions artifact retention: 14 days

Copy any existing `out/*.iso` files outside the checkout before rebuilding. The script uses a temporary work directory and writes ISO output under `out/`. Test the ISO in a virtual machine first; do not overwrite a real disk or phone boot partition. A successful build does not prove compatibility with every physical PC or GPU.

## Termux AI Room

The AI Room is a separate utility, not a required NeoOS dependency. Follow [ai-room/README.md](../ai-room/README.md), and run Termux-specific commands in the real Termux app rather than a Debian proot shell. If Android shared storage is needed, run `termux-setup-storage` and grant permission first.

Back up important agent folders and configuration before reinstalling tools or changing packages. Review the install script first; it can install packages and command-line tools and uses network bandwidth and storage.

The `ai-room/backup-safe.sh` script filters several common secret filenames and copies selected locations, but its copy pipeline is best-effort and may skip files on errors. Treat its archive as an additional backup, not a guaranteed full recovery image. Verify the archive and keep another copy when possible. Authentication may need to be repeated after recovery. The `ai-room/backup-local.sh` script can include credentials and agent state; protect its output and never upload it to this repository. No automated restore procedure is currently documented.

## Troubleshooting checklist

- Record the exact command and error before retrying.
- Check free disk space and inspect logs before attempting cleanup.
- Python tests: `python3 -m unittest test_neoos -v`.
- Web build: `npm run build` after dependencies are installed.
- Container logs: `docker compose logs --tail=100 linux`.
- Check [GitHub Actions](https://github.com/gw140427-rgb/neoos/actions) for the relevant workflow result. A pull-request build does not prove that GitHub Pages was deployed.
- Keep generated ISO files, Docker home-volume data, browser storage, and Termux AI data until a replacement has been verified.
