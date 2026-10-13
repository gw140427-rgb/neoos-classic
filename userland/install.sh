#!/bin/sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v apt-get >/dev/null 2>&1; then
  echo "이 설치 스크립트는 UserLAnd의 Debian/Ubuntu 세션용입니다." >&2
  exit 1
fi

if [ "$(id -u)" -eq 0 ]; then
  APT="apt-get"
elif command -v sudo >/dev/null 2>&1; then
  APT="sudo apt-get"
else
  echo "패키지 설치 권한이 없습니다. UserLAnd 세션에서 apt 권한을 확인하세요." >&2
  exit 1
fi

$APT update
$APT install -y python3 nodejs npm ca-certificates git

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js 설치가 확인되지 않았습니다." >&2
  exit 1
fi

node -e 'const v=process.versions.node.split(".").map(Number); if (v[0] < 20 || (v[0] === 20 && v[1] < 19)) { console.error("NeoOS 웹 서버에는 Node.js 20.19+ 또는 22.12+가 필요합니다. 현재: " + process.versions.node); process.exit(1); }'

npm install --no-audit --no-fund
npx vite build --outDir web/dist

echo
echo "설치 완료. 다음 명령으로 NeoOS를 실행하세요:"
echo "  sh userland/start.sh"
