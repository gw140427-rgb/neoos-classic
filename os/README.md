# NeoOS PC Edition

NeoOS PC Edition is the real-hardware Linux distribution track of NeoOS.

## Target

- x86_64 PCs
- Intel Core / AMD Ryzen CPUs
- Intel / AMD / NVIDIA GPUs
- UEFI and legacy BIOS boot through the Archiso releng profile
- KDE Plasma desktop
- NetworkManager
- Vulkan/Mesa graphics stack
- NVIDIA open kernel module package
- NeoOS hardware inspection command

## Build

On an Arch Linux build host:

    bash os/build.sh

The resulting ISO is written to `out/`.

GitHub Actions builds the ISO when `os/**` changes. Successful builds on `main` publish a prerelease containing a direct `.iso` asset and `.sha256` checksum; non-main builds are downloadable ZIP artifacts for 30 days. The download page resolves the latest published build.

## YangYang AI desktop app

The PC ISO includes a native **YangYang AI** app in the KDE application menu. It lets you select Local Ollama, OpenRouter, Google Gemini, Groq, DeepSeek, Qwen/Alibaba Cloud, Z.ai/GLM, Mistral AI, or Hugging Face; choose a preset model or type a custom model ID; and enter a provider endpoint and API key.

- Launch it from the KDE application menu or run `yangyang-ai` in a terminal.
- API keys are held in application memory only and are not saved to disk.
- Cloud requests are blocked until the session consent checkbox is enabled. Check the provider's current pricing and quota first.
- This is a first desktop prototype. It uses OpenAI-compatible chat endpoints; actual provider/model availability depends on the account and current API.
- Local Ollama requires a separately installed/running local inference server and downloaded model. The ISO does not include model weights.
- Provider switching, custom endpoint paths, and UI startup are covered by code-level tests, but a booted PC ISO and live provider calls must still be verified.

## Hardware

After booting the live system:

    neoos-hardware

This reports the CPU, PCI GPU, memory, storage, kernel and available OpenGL renderer information.

## Important

This first PC Edition is a live ISO prototype. It is the foundation for a future installable NeoOS system. It uses the Linux kernel and Linux hardware drivers, so CPU/GPU work is performed by the actual machine hardware rather than a browser simulation.

NVIDIA support depends on GPU generation and Linux driver support. The image includes the open NVIDIA kernel module packages.
