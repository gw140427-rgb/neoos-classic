# NeoOS 기능 범위 및 신뢰성 점검

이 문서는 현재 코드 구조와 저장소 변경 사항을 기록합니다. **CI 결과가 나오기 전까지는 새 변경 사항을 실행 테스트 완료로 간주하지 않습니다.**

## 현재 제품 경계

| 영역 | 구현 | 상태 | 범위 |
|---|---|---|---|
| Browser UI | React/Vite, 파일·메모·터미널 화면, YangYang AI | 실험 | 브라우저 데모와 API 클라이언트. 실제 OS나 실제 셸이 아님 |
| Podroid Linux | Docker Compose + Debian + `linux/bridge.py` | 컨테이너 프로토타입 | Podroid/Alpine 호스트 안에서 실행 |
| PC Edition | `os/build.sh`의 Archiso KDE Plasma x86_64 live ISO | 실험용 라이브 이미지 | Linux 커널 기반. 새 커널이 아니며 설치 가능성이 모든 PC에서 검증되지 않음 |
| Python CLI | `Neoos.py`, `test_neoos.py` | 레거시 CLI | 커널이나 완전한 OS가 아님 |
| Installer UI | `installer.py` | 데모 전용 | OS 설치, 디스크 변경, 계정 생성 또는 ISO 생성을 하지 않음 |
| Termux AI Room | `ai-room/` | 별도 유틸리티 | 설치·백업 스크립트. 기존 사용자 데이터를 보존해야 함 |

## 완료한 저장소 정리 변경

- README를 제품 트랙별로 다시 구성했습니다.
- Vercel과 GitHub Pages의 경로를 분리하고, GitHub Pages 배포는 main 브랜치에서만 실행하도록 설정했습니다.
- `docs/ARCHITECTURE.md`를 추가해 디렉터리와 유지보수 책임을 기록했습니다.
- 브라우저 UI에 실제 Linux 프로젝트를 여는 별도 허브를 추가하고, Files/Terminal을 데모라고 표시했습니다.
- Gemini API 키를 URL 쿼리 대신 요청 헤더로 보내도록 변경했습니다.
- CI를 Python 테스트, 웹 빌드, Debian 컨테이너 스모크 테스트로 통합했습니다.
- 중복 테스트/웹 빌드 워크플로, 오래된 Render keep-alive 워크플로, 공개 Cloudflare 터널 셸 워크플로를 제거했습니다.
- 저장소 루트의 오래된 Dockerfile은 존재하지 않는 `server.py`를 참조했으므로 제거했습니다.
- `installer.py`를 실제 설치가 아닌 데모로 명확히 표시하고, 오해를 주는 가짜 커널/디스크/계정 출력 대신 단순한 데모로 축소했습니다.
- `os/build.sh`가 기존 `out/` 폴더를 지우지 않도록 변경했습니다. 빌드 임시 디렉터리만 `mktemp`로 만들고 종료 시 정리합니다.
- `linux/bridge.py`의 셸 명령 실행은 기본 비활성화했습니다.

## 보안 — Linux 브리지

`linux/bridge.py`의 `POST /exec`는 셸 명령을 실행할 수 있으므로 인증이 필수입니다.

현재 동작:
- `NEOOS_BRIDGE_TOKEN`이 32자 미만이거나 비어 있으면 `503`을 반환하고 명령을 실행하지 않습니다.
- 유효한 토큰이 설정된 경우에도 `Authorization: Bearer <token>`가 일치해야 합니다.
- 토큰 비교는 `hmac.compare_digest`를 사용합니다.
- Compose에서 토큰을 전달할 수 있지만 기본값은 빈 문자열이므로 명령 실행은 기본적으로 비활성화됩니다.
- Compose 포트는 호스트에 공개되지 않습니다. 공개 인터넷에 브리지를 노출하지 마세요.
- 현재 브라우저 UI는 브리지와 연결되어 있지 않습니다.

이 방어는 공개 서비스로 배포할 준비가 되었다는 의미가 아닙니다. 네트워크 격리, 인증 설정, 입력 검증, 명령 실행 권한을 별도 보안 검토해야 합니다.

## CI 검증 범위

`.github/workflows/ci.yml`는 다음을 검사하도록 설정했습니다.

1. Python 3.10–3.13에서 `python -m unittest test_neoos -v`
2. Node.js 22에서 `npm install` 및 `npm run build`
3. `linux/Dockerfile` 이미지 빌드, 제한된 권한으로 컨테이너 실행, `/health` 확인
4. 인증 토큰 없이 `POST /exec` 요청 시 명령 실행이 비활성화되어 있는지 확인

`.github/workflows/neoos-pc-iso.yml`는 별도 워크플로로 PC ISO를 빌드합니다. ISO 빌드 성공 여부와 실제 하드웨어 호환성은 구분합니다.

## 남은 작업

- [x] PR CI 통과 — Python 3.10–3.13, Vite 빌드, Debian 컨테이너 상태 및 브리지 인증 검사
- [ ] GitHub Pages가 main 브랜치에서 실제로 배포되는지 확인 (PR 빌드는 배포하지 않음)
- [ ] PC ISO 워크플로 실행 결과 확인
- [ ] 실제 Podroid에서 컨테이너 실행 및 홈 볼륨 지속성 테스트
- [x] CI에서 브리지 기본 비활성, 무토큰 거부, 유효 토큰 실행 경로 확인
- [ ] 각 AI 제공자에 대해 유효한 키로 성공/실패 테스트를 별도로 기록
- [ ] 웹 UI와 컨테이너를 연결할 필요가 있는지 결정하기 전까지 임의의 셸 실행 기능을 UI에 추가하지 않기
- [ ] `boot/README.md`와 루트 `grub.cfg`의 사용 여부를 조사한 뒤 보관 또는 제거 결정

## 삭제 기준

파일을 삭제하기 전에 참조 관계, 실제 사용 여부, 테스트, 사용자 데이터 영향부터 확인합니다. 생성된 ISO, 로컬 볼륨, API 키, Termux/AI Room 데이터는 소스 코드 정리 대상이 아닙니다.
