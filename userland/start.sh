#!/bin/sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"

for cmd in python3 node; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "$cmd 가 없습니다. 먼저 sh userland/install.sh 를 실행하세요." >&2
    exit 1
  fi
done
if [ ! -f web/dist/index.html ]; then
  echo "웹 파일이 없습니다. 먼저 sh userland/install.sh 를 실행하세요." >&2
  exit 1
fi

TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export NEOOS_BRIDGE_TOKEN="$TOKEN"
export NEOOS_LINUX_HOME="$HOME"

# UserLAnd 모드: 두 서버 모두 Android 기기 내부 루프백에만 바인딩합니다.
HOST=127.0.0.1 PORT=8081 python3 linux/bridge.py &
BRIDGE_PID=$!
cleanup() {
  kill "$BRIDGE_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

sleep 1
echo "NeoOS 실행 중: Android 브라우저에서 http://127.0.0.1:8080 을 여세요."
echo "실제 셸 명령은 UserLAnd Debian 세션의 현재 사용자 권한으로 실행됩니다."
echo "종료하려면 이 터미널에서 Ctrl+C를 누르세요."
HOST=127.0.0.1 PORT=8080 NEOOS_LINUX_BRIDGE_URL=http://127.0.0.1:8081 node web/server.mjs
