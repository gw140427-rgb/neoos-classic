#!/usr/bin/env python3
"""YangYang Agent: a small, tool-using assistant for a local project workspace.

Uses an OpenAI-compatible chat-completions endpoint. It never runs arbitrary shell
commands: only a small, explicit set of checks is available as tools.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"
MAX_TOOL_ROUNDS = 6
MAX_FILE_BYTES = 200_000

SYSTEM_PROMPT = """You are YangYang Agent, a helpful general AI assistant with optional project tools.
Be honest about uncertainty and distinguish suggestions from actions actually completed.
Use tools only when useful. The workspace is a user's project: preserve existing data,
make small targeted changes, inspect files before editing, and explain what changed.
Never ask for or print API keys. Do not claim tests passed unless their tool output says so.
Available checks are intentionally limited; do not try to bypass those limits.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files under the workspace, excluding common generated and hidden folders.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Relative directory, default '.'"}},
                "required": [],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a UTF-8 text file inside the workspace. Inspect before proposing edits.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or replace a UTF-8 text file inside the workspace, only after asking the user for confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_check",
            "description": "Run one predefined safe project check. No arbitrary shell commands are accepted.",
            "parameters": {
                "type": "object",
                "properties": {
                    "check": {
                        "type": "string",
                        "enum": ["python-tests", "web-build", "git-status", "diff-check"],
                    }
                },
                "required": ["check"],
                "additionalProperties": False,
            },
        },
    },
]


def tools_for_mode(mode: str) -> list[dict[str, Any]]:
    """Return only tools permitted for the selected agent profile."""
    if mode not in {"plan", "review", "build"}:
        raise ValueError(f"Unknown agent mode: {mode}")
    if mode == "build":
        return TOOLS
    # Like a coding agent's plan/review profile, these modes are strictly read-only.
    return [
        tool for tool in TOOLS
        if tool["function"]["name"] in {"list_files", "read_file"}
    ]


SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", "dist", "build"}
CHECKS = {
    "python-tests": [sys.executable, "-m", "unittest", "discover", "-v"],
    "web-build": ["npm", "run", "build"],
    "git-status": ["git", "status", "--short"],
    "diff-check": ["git", "diff", "--check"],
}


def resolve_workspace(workspace: str | Path) -> Path:
    root = Path(workspace).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Workspace is not a directory: {root}")
    return root


def safe_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError("Path is outside the workspace.")
    return candidate


def list_files(root: Path, relative: str = ".") -> dict[str, Any]:
    base = safe_path(root, relative)
    if not base.is_dir():
        return {"error": "Not a directory"}
    entries = []
    for item in sorted(base.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if item.name in SKIP_DIRS or item.name.startswith("."):
            continue
        entries.append({"name": item.name, "type": "directory" if item.is_dir() else "file"})
    return {"path": str(base.relative_to(root) or "."), "entries": entries[:200]}


def read_file(root: Path, relative: str) -> dict[str, Any]:
    path = safe_path(root, relative)
    if not path.is_file():
        return {"error": "File not found"}
    if path.stat().st_size > MAX_FILE_BYTES:
        return {"error": f"File exceeds {MAX_FILE_BYTES} byte safety limit"}
    try:
        return {"path": str(path.relative_to(root)), "content": path.read_text(encoding="utf-8")}
    except UnicodeDecodeError:
        return {"error": "Only UTF-8 text files can be read"}


def write_file(root: Path, relative: str, content: str, *, confirm: bool = False) -> dict[str, Any]:
    path = safe_path(root, relative)
    if not confirm:
        return {"status": "confirmation_required", "path": str(path.relative_to(root)),
                "message": "Ask the user to confirm this exact write before retrying."}
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        return {"error": f"Content exceeds {MAX_FILE_BYTES} byte safety limit"}
    if path.exists() and not path.is_file():
        return {"error": "Target exists and is not a regular file"}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return {"status": "written", "path": str(path.relative_to(root)), "bytes": len(content.encode("utf-8"))}


def run_check(root: Path, check: str) -> dict[str, Any]:
    if check not in CHECKS:
        return {"error": "Check is not allowlisted"}
    command = CHECKS[check]
    try:
        result = subprocess.run(
            command, cwd=root, text=True, capture_output=True, timeout=120, check=False,
            env={**os.environ, "CI": "1"},
        )
        return {
            "check": check,
            "exit_code": result.returncode,
            "stdout": result.stdout[-12000:],
            "stderr": result.stderr[-12000:],
            "passed": result.returncode == 0,
        }
    except FileNotFoundError as exc:
        return {"check": check, "error": f"Required program unavailable: {exc.filename}"}
    except subprocess.TimeoutExpired:
        return {"check": check, "error": "Check timed out after 120 seconds"}


def execute_tool(root: Path, name: str, args: dict[str, Any], *, mode: str = "build") -> dict[str, Any]:
    if mode not in {"plan", "review", "build"}:
        return {"error": f"Unknown agent mode: {mode}"}
    if mode != "build" and name in {"write_file", "run_check"}:
        return {"error": f"Tool {name} is disabled in {mode} mode; no changes or commands were run."}
    try:
        if name == "list_files":
            return list_files(root, args.get("path", "."))
        if name == "read_file":
            return read_file(root, args["path"])
        if name == "write_file":
            target = safe_path(root, args["path"])
            print(f"\nYangYang Agent wants to write: {target.relative_to(root)}")
            answer = input("Allow this file write? Type YES to confirm: ").strip()
            return write_file(root, args["path"], args["content"], confirm=(answer == "YES"))
        if name == "run_check":
            return run_check(root, args["check"])
        return {"error": f"Unknown tool: {name}"}
    except (ValueError, KeyError, OSError) as exc:
        return {"error": str(exc)}


class Agent:
    def __init__(self, api_key: str, model: str, base_url: str, workspace: Path, mode: str = "build"):
        if mode not in {"plan", "review", "build"}:
            raise ValueError(f"Unknown agent mode: {mode}")
        self.mode = mode
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.workspace = workspace
        self.messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    def _request(self) -> dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": self.messages,
            "tools": tools_for_mode(self.mode),
            "tool_choice": "auto",
            "temperature": 0.2,
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/gw140427-rgb/neoos",
                "X-Title": "YangYang Agent",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(2000).decode("utf-8", errors="replace")
            raise RuntimeError(f"Model API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Could not reach model API: {exc.reason}") from exc

    def reply(self, user_text: str) -> str:
        self.messages.append({"role": "user", "content": user_text})
        for _ in range(MAX_TOOL_ROUNDS):
            data = self._request()
            choices = data.get("choices") or []
            if not choices:
                raise RuntimeError("Model API returned no choices.")
            message = choices[0].get("message") or {}
            self.messages.append(message)
            calls = message.get("tool_calls") or []
            if not calls:
                return message.get("content") or "(모델이 텍스트 답변을 반환하지 않았어요.)"
            for call in calls:
                fn = call.get("function") or {}
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                    result = execute_tool(self.workspace, fn.get("name", ""), args, mode=self.mode)
                except (json.JSONDecodeError, TypeError) as exc:
                    result = {"error": f"Invalid tool arguments: {exc}"}
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": json.dumps(result, ensure_ascii=False),
                })
        return "도구 호출 한도에 도달했어요. 지금까지의 결과를 바탕으로 다시 요청해 주세요."


def main() -> int:
    parser = argparse.ArgumentParser(description="YangYang Agent for a local project workspace")
    parser.add_argument("workspace", nargs="?", default=".", help="project directory (default: current directory)")
    parser.add_argument(
        "--mode", choices=("plan", "review", "build"), default="build",
        help="plan/review are read-only; build enables confirmation-gated writes and allowlisted checks",
    )
    args = parser.parse_args()
    try:
        root = resolve_workspace(args.workspace)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2

    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GROQ_API_KEY")
    if not key:
        print("API 키가 없어요. OPENROUTER_API_KEY 또는 GROQ_API_KEY 환경변수로 설정해 주세요.")
        return 2
    base = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL)
    model = os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
    agent = Agent(key, model, base, root, mode=args.mode)
    print(f"YangYang Agent | mode={args.mode} | model={model} | workspace={root}")
    print("종료: /exit | 도움: /help | 키는 화면에 입력하지 말고 환경변수로 설정하세요.")
    while True:
        try:
            prompt = input("\n너> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n종료합니다.")
            break
        if prompt == "/exit":
            break
        if prompt == "/help":
            print("plan/review는 읽기 전용입니다. build에서만 파일 쓰기(YES 확인)와 허용된 검사 4개를 사용할 수 있어요.")
            continue
        if not prompt:
            continue
        try:
            print("\n양양이> " + agent.reply(prompt))
        except RuntimeError as exc:
            print(f"API 오류: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
