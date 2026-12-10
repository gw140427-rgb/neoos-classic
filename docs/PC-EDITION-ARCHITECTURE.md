# NeoOS PC Edition — LFS Architecture

Status: **design and repository scaffold only**. This document does not imply that a bootable image exists.

## Product decision

The PC Edition target is a lightweight x86-64 Linux operating system assembled using Linux From Scratch (LFS), with local-first YangYang AI. The initial target is older/low-resource PCs. A 32-bit build is out of scope for the first milestone.

## Repository and compatibility strategy

- `os/` remains the existing Archiso/KDE prototype and is not deleted or silently converted.
- `os-lfs/` is the isolated LFS implementation track.
- Existing website, Termux AI Room, Podroid/Docker container, OpenClaw data, user files, secrets and generated ISO artifacts are out of scope for cleanup.
- No script in this track may format a disk, write a boot sector, change host boot configuration, stop existing services, or delete previous build outputs by default.
- Migration from Archiso to LFS requires a separate decision after LFS image boot tests and feature parity review.

## Layered architecture

1. **Hardware/firmware:** x86-64 CPU, RAM, storage, UEFI first; legacy BIOS only after independent testing.
2. **Boot and kernel:** a pinned Linux kernel configuration and bootloader, with required storage, input, display and network drivers.
3. **LFS base:** pinned toolchain and source packages, glibc, core utilities, init/system service layer, device management and networking.
4. **NeoOS Lite session:** start with a small X11 window manager/session, a terminal and file manager; evaluate a heavier desktop only if measurements justify it.
5. **NeoOS services:** explicit service definitions, health/status reporting, settings, package manifest, logs, backup/restore and update verification.
6. **YangYang AI:** local inference process using a CPU-capable runtime such as llama.cpp; model files are optional, downloaded separately, checksum-verified and never bundled by default.
7. **User interface:** lightweight desktop launcher and local AI chat UI communicating with a loopback-only service by default.

## Memory policy

The base system must boot and remain usable without an AI model loaded. Model loading is on demand. The model selector must check available memory and show an estimate/warning before loading; it must not promise a fixed tokens-per-second rate. A 2 GiB system is a stretch target for basic operation, not a verified minimum or a guarantee of usable local inference.

## Reproducibility and supply chain

- Pin the LFS book release and each source archive version.
- Record upstream URLs and SHA-256 checksums.
- Keep build manifests, kernel config, package list and build logs as artifacts.
- Use isolated workspaces and non-root build steps where the LFS instructions permit; privileged operations must be limited and documented.
- Never use `curl | sh` for privileged setup.
- Verify downloaded archives before extraction.
- Do not overwrite an existing artifact; create versioned output names.

## Verification gates

A feature is **implemented** only when its code/configuration is committed. It is **tested** only when a reproducible test has run and its result is recorded. A successful package build alone does not establish successful boot or hardware compatibility.

Required gates: source checksum validation; clean base build; kernel/bootloader build; VM boot to login; network and storage smoke tests; no-disk-write safety audit; idle memory measurement; offline local inference test with a separately supplied model; ISO checksum and boot test.

## Known limitations

LFS is a book for building a Linux system, not a ready-made desktop distribution. It requires a capable build host and substantial integration work. The user's Android phone is not the planned LFS build host. Old GPU support, Wi-Fi firmware, suspend, sound, UEFI/BIOS variations, and local-model speed need hardware-specific testing.
