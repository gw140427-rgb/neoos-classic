# NeoOS

NeoOS는 **휴대폰 환경에서 Linux 컨테이너를 실험하고, 브라우저 기반 작업 공간과 AI 채팅을 함께 개발하는 개인 오픈소스 프로젝트**입니다. 아직 완성된 운영체제나 범용 서버 관리 플랫폼은 아닙니다.

## 프로젝트의 두 영역

### 1. Podroid + Docker 기반 Linux 컨테이너

현재 저장소의 컨테이너 구성은 Podroid의 Alpine Linux에서 Docker로 Debian 컨테이너를 실행합니다.

```text
Podroid / Alpine Linux
└── Docker Compose
    └── neoos-linux (Debian)
```

실행 방법:

```sh
git clone https://github.com/gw140427-rgb/neoos.git
cd neoos
docker compose up -d --build
docker compose ps
docker exec -it neoos-linux /bin/bash
```

주요 파일:
- `compose.yaml` — 컨테이너 설정과 리소스 제한
- `linux/Dockerfile` — Debian 이미지 구성
- `linux/bridge.py` — 컨테이너 내부 브리지의 상태 확인 및 명령 실행 API

**보안 주의:** `linux/bridge.py`의 `POST /exec`는 전달받은 셸 명령을 실행합니다. Compose 설정은 포트를 호스트에 공개하지 않지만, 브리지를 공개 네트워크에 노출하거나 인증 없이 외부에서 접근 가능하게 만들면 안 됩니다. 현재 브리지는 공개 서비스용으로 검증되지 않았습니다.

### 2. 브라우저 기반 NeoOS UI와 YangYang AI

저장소에는 React + Vite 웹 UI도 있습니다. 파일 목록, 메모, 설정, 터미널 화면은 현재 브라우저 저장소와 JavaScript로 구현된 **실험용 시뮬레이션**입니다.

- 브라우저의 파일·메모는 `localStorage`에 저장됩니다. Debian 컨테이너의 실제 파일 시스템과 연결되어 있지 않습니다.
- 터미널 화면의 명령은 실제 Linux 셸에서 실행되지 않습니다.
- YangYang AI는 Gemini, OpenRouter, Groq, Hugging Face API에 직접 요청하도록 작성되어 있습니다. 제공자별 계정·모델·무료 한도가 필요하며, 실제 API 연결은 각 제공자의 유효한 키로 별도 확인해야 합니다.
- AI 대화 기록은 브라우저 `localStorage`에 저장되고, API 키는 컴포넌트 상태에만 보관하도록 작성되어 있습니다. 공용 기기에서는 사용 후 키 입력란을 비우세요.

웹 UI를 실제 Linux 관리 도구로 설명하거나, 아직 검증되지 않은 기능을 완성된 기능으로 표시하지 않습니다.

## 현재 범위와 검증 상태

프로젝트 범위, 기능 분류, 알려진 위험과 우선순위는 [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)에 기록합니다. 구현 상태가 바뀌면 해당 문서와 테스트 결과를 함께 갱신합니다.

- **핵심 후보:** Podroid/Docker 환경에서 제한된 Debian 컨테이너를 실행하고 상태를 확인하는 흐름
- **실험 기능:** 브라우저 UI, 시뮬레이션 터미널, YangYang AI 제공자 연결
- **레거시 코드:** `Neoos.py`, `installer.py` 및 관련 테스트. 현재 컨테이너 구성과의 통합 여부는 별도 확인이 필요합니다.

새 기능을 늘리기 전에 실제 사용 흐름, 보안 경계, 테스트 재현성부터 개선하는 것을 우선합니다.

## 개발 및 테스트

웹 UI 빌드:

```sh
npm install
npm run build
```

Python CLI 테스트:

```sh
python3 -m unittest test_neoos -v
```

각 테스트 명령은 해당 런타임과 의존성이 준비된 환경에서 실행하세요. 빌드 성공만으로 실제 AI 제공자 연결이나 Linux 컨테이너 동작 전체가 검증되는 것은 아닙니다.

## 라이선스

MIT License — [LICENSE](LICENSE) 참고.
