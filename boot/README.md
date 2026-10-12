# Archived boot-image experiment

This directory contains notes and a GRUB configuration from an earlier NeoOS boot-image experiment. These files are **not used by the current PC Edition build**.

The canonical experimental PC Linux path is now:
- Guide: [../os/README.md](../os/README.md)
- Build script: [../os/build.sh](../os/build.sh)
- CI workflow: [../.github/workflows/neoos-pc-iso.yml](../.github/workflows/neoos-pc-iso.yml)

The archived `legacy-grub.cfg` refers to an Alpine-style boot layout and is not a validated boot configuration. Do not use it to boot or install NeoOS without adapting and testing it for a specific image.

NeoOS PC Edition is an x86_64 live ISO prototype using the Linux kernel. It is not intended to boot directly on the Galaxy A16 and is not yet a supported installer.
