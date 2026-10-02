> **📌 이 템플릿을 처음 사용한다면**
> 아래 내용을 프로젝트에 맞게 채우고, 이 안내 블록(문서 맨 위 `>` 인용문 3줄)은 삭제하세요.
> 시작 순서는 `docs/TEMPLATE_GUIDE.md`의 "새 프로젝트 시작 체크리스트"를, 구조/규칙 자체를 바꾸고 싶다면 같은 문서의 결정 목록을 먼저 읽어보세요.

# {프로젝트명}

![status](https://img.shields.io/badge/status-active-brightgreen)
![python](https://img.shields.io/badge/python-3.12%2B-blue)
![owner](https://img.shields.io/badge/owner-{담당자명}-lightgrey)

한 줄 요약: 이 프로젝트가 무엇을 하는지 한 문장으로.

## Overview

- **목표**: 이 프로젝트가 해결하려는 문제
- **담당자**: {이름}
- **상태**: Active / Maintenance / Archived (상태 바뀌면 위 배지도 함께 갱신)

## 결과 요약

핵심 결과를 여기에 요약합니다 (표, 그래프 이미지, 스크린샷 등).
상세 실험 기록은 [`docs/experiments/`](docs/experiments/)를 참고하세요.

| 지표 | 값 | 비고 |
|------|-----|------|
| - | - | - |

## Quickstart

사전 준비: [uv](https://docs.astral.sh/uv/) 설치 (Python은 `.python-version`에 맞춰 uv가 자동 설치), `make`.

```bash
make setup   # 의존성 설치 (uv sync)
make check   # 품질 게이트 — 단계는 Makefile 참조 (아키텍처 검사는 import-linter 활성화 후)
```

코드 수정 후에는 항상 `make format` → `make check`를 실행합니다.

> **Windows**: Git for Windows가 필요합니다 (Claude Code의 Bash 도구와 훅이 Git Bash로 실행됨). `make`는 `winget install -e --id ezwinports.make`로 한 번 설치하고, 명령은 Git Bash에서 실행하세요.
> 프로젝트는 OneDrive 등 동기화 폴더 **밖**의 짧은 경로(예: `C:\dev\<repo>`)에 두세요 — 경로가 길면(260자 제한) `.venv` 안의 컴파일 확장 모듈(mypy 등) 로드가 깨지고, `.venv` 동기화 부담도 큽니다. 불가피하면 `UV_PROJECT_ENVIRONMENT`로 venv만 짧은 경로에 둘 수 있습니다.

## 폴더 구조

```
.
├── {도메인명}/          # 소스 코드 top-level 패키지 (이름은 자유, 하나만 유지)
│   └── eval/            # (선택) 평가 데이터셋으로 정량 평가하는 코드 — docs/experiments/의 서술형 기록과는 별개
├── scripts/             # 실행 진입점 스크립트 (uv run -m scripts.<이름>; 로직은 패키지에)
├── prompts/             # 사용한 프롬프트 버전 스냅샷 (순번 등으로 이력 추적)
├── outputs/             # README에 보여줄 대표 결과 샘플만 커밋 (런 산출물은 runs/ 등 gitignore)
├── data/                # (gitignore) 원본·중간 데이터 — 커밋 금지
├── notebooks/           # (선택) 탐색용 — 결론은 docs/experiments/로, 커밋 전 출력 셀 정리
├── tests/               # 테스트 (예시: 데이터 계약 검증 패턴) + conftest.py
├── docs/
│   ├── INDEX.md         # 문서 색인 (템플릿 방법론 문서 포함)
│   ├── conventions/     # 커밋 컨벤션 등 규칙 문서
│   ├── experiments/     # 실험 결과 상세 기록 (active/ 진행중, archive/ 과거·보존)
│   ├── CODEBASE_SANITY.md       # 방법론: 건강한 코드 지형 만들기
│   ├── CODE_CARTOGRAPHY.md      # 방법론: 에이전트용 코드 지도 만들기
│   ├── CLAUDE_MD_DESIGN_GUIDE.md  # 참고(영문): CLAUDE.md 계층 설계 일반론
│   └── TEMPLATE_GUIDE.md        # 템플릿 설계 결정(ADR)·새 프로젝트 시작 체크리스트
├── .claude/
│   ├── rules/GOTCHAS.md # 전역 함정 (매 세션 자동 로드)
│   ├── ARCHITECTURE.md  # 진입점·의존성 지도 (필요할 때 읽음)
│   ├── LEXICON.md       # 도메인 용어집 (필요할 때 읽음)
│   ├── hooks/           # 지도 갱신 확인 Stop 훅
│   └── settings.json    # 훅 등록
├── .github/             # CI 백스톱(lint+test) 워크플로우, 이슈 템플릿
├── secrets/             # (로컬 전용, gitignore — 저장소에 없음) 비밀값
├── .env.example         # 환경변수 안내 (실제 값은 .env, 로딩은 uv run --env-file)
├── .python-version      # uv가 쓰는 Python 버전 (CI와 동일)
├── .gitattributes       # 줄바꿈 LF 고정 (OS 혼합 팀)
├── .gitignore           # 비밀값·데이터·산출물·캐시 제외 (결정 29)
├── pyproject.toml / uv.lock  # 의존성·도구 설정·버전 고정
├── Makefile             # setup / run / test / format / check 표준 명령
├── CLAUDE.md            # AI 코딩 에이전트용 프로젝트 가이드 (규칙·폴더 역할·완료 기준)
└── README.md            # 이 파일
```

에이전트 규칙·폴더 역할은 [`CLAUDE.md`](CLAUDE.md)에, 진입점·의존성 지도는 [`.claude/ARCHITECTURE.md`](.claude/ARCHITECTURE.md)에 기록하고 최신 상태로 유지하세요.

## 기술 스택

핵심 언어/런타임과 주요 프레임워크·모델만 간단히 나열합니다 (전체 의존성은 `pyproject.toml` 참고).

- Python 3.12+, uv
- {핵심 프레임워크/모델, 예: LangGraph, Vertex AI}

## 아키텍처 다이어그램 (선택)

파이프라인이나 에이전트 간 상호작용이 복잡해서 글로만 설명하기 어렵다면, Mermaid 다이어그램을 추가하세요 (LangGraph 한정이 아니라 구조가 복잡한 경우 일반적으로 권장).

```mermaid
flowchart LR
    A[Input] --> B[처리 단계]
    B --> C[Output]
```

## 어디부터 읽을까

1. 이 README — 개요·현재 결과
2. [`docs/experiments/active/`](docs/experiments/active/) — 지금 유효한 실험 분석
3. [`docs/INDEX.md`](docs/INDEX.md) — 나머지 문서 색인 (커밋 컨벤션, 템플릿 방법론·결정)
4. [`CLAUDE.md`](CLAUDE.md) — 에이전트 규칙·명령 (구조 지도는 `.claude/ARCHITECTURE.md`)

---

마지막 업데이트: {YYYY-MM-DD} · 담당자: {이름}
