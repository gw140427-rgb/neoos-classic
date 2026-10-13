# YangYang Agent (experimental v1)

A small, real, tool-using AI agent for a project folder. It chats through an OpenAI-compatible
chat-completions API and can list/read project files, propose edits, and run a short allowlist
of checks. It is separate from the NeoOS browser demo.

## Requirements

- Python 3.10+
- A compatible model API account and API key. Free quotas depend on the provider and can change.
- No extra Python packages; it uses the standard library.

## Run

From the NeoOS repository root:

```sh
export OPENROUTER_API_KEY='your-key'
export OPENAI_MODEL='openrouter/free'
python3 agent/yangyang_agent.py . --mode plan
# Read-only code review
python3 agent/yangyang_agent.py . --mode review
# Edit-capable mode (asks for YES before every write)
python3 agent/yangyang_agent.py . --mode build
```

For Groq or another OpenAI-compatible endpoint, set the provider-specific key and endpoint:

```sh
export GROQ_API_KEY='your-key'
export OPENAI_BASE_URL='https://api.groq.com/openai/v1'
export OPENAI_MODEL='your-provider-tool-capable-model'
python3 agent/yangyang_agent.py .
```

The model and free-tier availability are provider-controlled; a free account does not guarantee
unlimited requests. Never put keys in source files or commit them.

## Agent modes

- `plan`: read-only project exploration and planning; only list/read tools are exposed.
- `review`: read-only review; only list/read tools are exposed.
- `build`: can request file writes (each requires typing `YES`) and run the four predefined checks.
- The mode policy is enforced both in the model tool schema and in local tool dispatch, so a model response that tries to call a blocked tool is rejected.
- Default mode is `build` for backward compatibility. Use `--mode plan` or `--mode review` when you want no file changes or command execution.

## Safety boundaries

- Workspace paths are resolved and prevented from escaping the selected workspace.
- Reads are limited to UTF-8 text files up to 200 KB.
- Every write requires typing `YES` in the terminal.
- Tool commands are an explicit allowlist: Python unittest discovery, `npm run build`,
  `git status --short`, and `git diff --check`. No arbitrary shell tool exists.
- Checks time out after 120 seconds. The agent does not delete files or merge Git branches.
- This is an experimental starter, not a hardened multi-user service. Do not expose it as a
  public server or give it access to secrets or important personal files.

## Known limitations

This experimental version does not run persistently in the background, host other users' servers, or provide
unlimited/free model inference. It runs while the terminal session is active. Provider tool-call
support and model names must be verified with the selected provider.
