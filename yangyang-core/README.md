# YangYang AI Core (experimental)

This folder starts the native Python core for NeoOS PC Edition. It is deliberately separate from the existing browser chat, PC ISO build, Podroid container, and Termux AI Room.

## Implemented foundation

- Model/provider metadata independent of vendor SDKs.
- Explicit free-first model selection; paid models are excluded unless explicitly enabled.
- Cost estimation and a spending guard.
- An OpenAI-compatible chat adapter using Python's standard library.
- Tests use fake responses; they do not require API keys or contact any model service.

## Use the provider adapter

The adapter sends a request only when `chat()` is called. It expects an API compatible with `POST /v1/chat/completions`. Local inference servers may offer this endpoint, but their model names and compatibility must be checked on the server.

```python
from providers import OpenAICompatibleProvider

provider = OpenAICompatibleProvider(
    "http://127.0.0.1:11434",
    # Optional for servers that require it. Do not hard-code secrets.
    api_key=None,
)
result = provider.chat(
    model="YOUR_LOCAL_MODEL_NAME",
    messages=[{"role": "user", "content": "Hello"}],
)
print(result.text)
```

For a remote paid provider, load credentials from a secret store or environment variable and run the budget authorization check before making the request. The adapter does not automatically select a provider, track spending persistently, or bypass free-tier limits.

## Quick check

From the repository root:

```sh
python3 -m unittest discover -s yangyang-core/tests -v
```

Python 3.10+ is recommended. Keep credentials in environment variables or a local secret store; never commit them.

## Status

This is an experimental core, not a trained YangYang foundation model and not yet wired into the PC desktop UI. A compatible API adapter is not proof that a model is installed or running. Provider availability, live credentials, model inference, desktop integration, and PC ISO boot remain separate validation steps.
