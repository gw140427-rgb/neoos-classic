# NeoOS PC Edition — LFS track

This directory is a new, isolated Linux From Scratch (LFS) development track. It does not replace or modify the existing `os/` Archiso prototype. The existing ISO workflow remains the current canonical build until this track has a reproducible bootable image and the project explicitly migrates.

## Product goals

- x86-64 first; consider 32-bit machines only after a separate feasibility review.
- Minimal base system, lightweight graphical session, and local-first YangYang AI.
- Build on a dedicated Linux x86-64 host/CI runner, not on the user's Galaxy A16.
- Never write to physical disks as part of build or test scripts.
- Keep model files, user data, credentials, Docker volumes, and existing NeoOS services outside the build output.

## Current status

This is a scaffold and plan, not a working distribution. No LFS root filesystem, kernel image, bootloader, installer, ISO, desktop, or AI runtime is produced yet.

## First step: read-only host preflight

Run `bash os-lfs/scripts/preflight.sh` on a Linux build host. It only reports architecture, RAM, disk space, and tool availability. It does not install packages, download sources, alter system configuration, or build an image.

## Planned milestones

1. Read-only preflight and architecture documentation.
2. Pin an LFS book version and source checksums; define reproducible build inputs.
3. Build a minimal base in a dedicated workspace, following the official LFS book.
4. Add kernel, init system, bootloader and a disposable VM smoke test.
5. Add a lightweight X11 desktop and hardware/network checks.
6. Add a CPU-first `llama.cpp` runtime and optional small GGUF model support.
7. Produce a live ISO only after repeatable VM boot and data-safety checks.

See [architecture](../docs/PC-EDITION-ARCHITECTURE.md) and [roadmap](../docs/PC-EDITION-ROADMAP.md).
