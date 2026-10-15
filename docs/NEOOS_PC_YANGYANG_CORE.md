# NeoOS PC Edition + YangYang AI Core roadmap

## Product direction

NeoOS PC Edition is the PC operating environment; YangYang AI Core is its native intelligence layer. The first release builds on Linux rather than claiming to be a new kernel. The existing browser app, Podroid container, PC live ISO, and Termux AI Room remain distinct until integration is implemented and tested.

## Product principles

1. **Local-first, provider-flexible:** support local models and external model providers behind one interface.
2. **Free and paid:** make both possible, but never silently opt a user into paid usage.
3. **Explicit budget controls:** paid calls require explicit permission and must respect a user-configured budget.
4. **Data preservation:** do not delete existing project files, local volumes, chat history, backups, or generated ISO files during feature work.
5. **Security boundaries:** AI tool execution must use an allowlist, scoped permissions, confirmation for destructive actions, and audit logs. No arbitrary shell access by default.
6. **Evidence over claims:** provider connections, builds, ISO boot, and hardware support are separate checks. Do not call them verified without recorded results.

## Current milestone: AI Core foundation

The new `yangyang-core/` Python package provides dependency-free model metadata, free-first model selection, and an in-memory budget guard. Unit tests cover the initial policy. It performs no network calls and does not read credentials.

## Roadmap

### M1 — Foundation
- [x] Separate Python core directory
- [x] Model metadata and cost estimate
- [x] Free-first selection and explicit paid opt-in
- [x] Spending ceiling guard and unit tests
- [x] Add the tests to CI
- [ ] Confirm the pull-request CI result

### M2 — Provider adapters
- Add a common chat adapter protocol.
- Implement local OpenAI-compatible endpoint support first.
- Add external providers behind environment-configured credentials.
- Never commit keys; redact them from logs.
- Test mocked responses and errors before live provider checks.

### M3 — Desktop integration
- [x] Add a first YangYang AI desktop chat app to the PC ISO and KDE application menu.
- [ ] Verify live provider calls and boot the rebuilt ISO in a VM.
- [ ] Replace the standalone window with a desktop panel if needed.
- Show selected model, local/remote status, usage, estimated/actual cost when available, and budget state.
- Keep browser UI and Linux system permissions separate.

### M4 — OS-aware agent
- Begin with read-only system information and explicitly allowed tools.
- Require confirmation before writes, package installs, process changes, or destructive operations.
- Add audit history and an emergency disable switch.

### M5 — Local model and learning path
- Detect available RAM, CPU, GPU, and storage before suggesting a model.
- Start with existing pretrained models and optional fine-tuning when hardware/data allow.
- Treat training a foundation model from scratch as a separate high-resource research project, not a prerequisite for a useful YangYang AI product.

### M6 — PC image integration
- Package the core only after dependency, startup, and resource tests pass.
- Build the x86_64 live ISO in CI and test it in a VM before attempting real hardware.
- Do not overwrite disks or Android boot partitions as part of development.

## Non-goals for the first milestone

- Claiming a new kernel or a complete independent operating system.
- Unattended paid API calls.
- Arbitrary shell execution by the AI.
- Automatically modifying the existing PC ISO, browser chat, Docker volumes, or Termux environment.
