# YangYang AI Core (experimental)

This folder starts the native Python core for NeoOS PC Edition. It is deliberately separate from the existing browser chat, PC ISO build, Podroid container, and Termux AI Room.

## First milestone

- Model/provider metadata independent of any vendor SDK.
- Explicit free-first selection.
- Paid models are excluded unless the caller explicitly enables them.
- A local usage ledger can enforce a configured spending ceiling.
- No API keys, network calls, shell execution, or operating-system changes are performed by this foundation.

## Status

This is a foundation library, not yet a trained YangYang model and not yet wired into the desktop UI. Provider adapters and local-model inference are separate milestones. Tests use Python's standard library.

## Quick check

From the repository root:

```sh
python3 -m unittest discover -s yangyang-core/tests -v
```

Python 3.10+ is recommended. Keep credentials in environment variables or a local secret store; never commit them.
