# NeoOS PC Edition — Delivery Roadmap

Status: planned; no LFS build or ISO test has run as part of this change.

## Milestone 0 — safe foundation (current)

- [x] Create a separate `os-lfs/` track without changing `os/`.
- [x] Document architecture, safety rules and acceptance gates.
- [x] Add a read-only host preflight script.
- [ ] Run shell syntax and behavior tests on a Linux host.
- [ ] Review CI and repository protection before enabling builds.

## Milestone 1 — reproducible LFS base

- Pin an official LFS book release appropriate to the target date.
- Create a source manifest with versions, canonical upstream URLs and SHA-256 checksums.
- Implement build steps incrementally in a disposable workspace.
- Keep downloaded sources and toolchain caches separate from final root filesystem.
- Acceptance: clean build from documented inputs; no modification to host services or user data.

## Milestone 2 — bootable minimal system

- Add kernel config, init/system services, device management, network and bootloader.
- Create a VM-only disk image or ISO artifact in a versioned output path.
- Acceptance: VM reaches a login prompt; reboot succeeds; serial/console logs are retained; no host disk is touched.

## Milestone 3 — Lite desktop

- Add X11 and a minimal window manager, terminal, file manager and network UI.
- Measure idle RAM and startup time in a documented VM profile.
- Acceptance: login, launch apps, access virtual disk and network; publish actual measurements.

## Milestone 4 — local YangYang AI

- Integrate a CPU-first inference runtime and a local loopback API.
- Support externally supplied, checksum-verified GGUF models.
- Check memory before loading and unload models on request/idle policy.
- Acceptance: offline prompt/response test with recorded model hash, RAM use and latency.

## Milestone 5 — ISO and hardware matrix

- Generate a versioned ISO with checksum and build manifest.
- Test UEFI in a VM; test legacy BIOS only if the boot path is explicitly included.
- Test at least one older physical PC before making hardware compatibility claims.
- Acceptance: boot logs, hardware inventory, idle memory, network and shutdown/reboot results published.

## Milestone 6 — release candidate

- Audit update, rollback, user-data separation and installer safety.
- Never auto-format a disk. Installation must require explicit target selection and a second confirmation.
- Preserve the existing Archiso track until LFS passes release gates and a migration decision is documented.

## Definition of done

A milestone is not complete because a plan or file exists. Mark it complete only with a commit plus test evidence. Record failed and skipped tests as well as passing ones.
