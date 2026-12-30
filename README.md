> **📌 이 템플릿을 처음 사용한다면**
> 아래 내용을 프로젝트에 맞게 채우고, 이 안내 블록(`>` 인용문)은 삭제하세요.
> 구조/규칙 자체를 바꾸고 싶다면 먼저 `docs/TEMPLATE_GUIDE.md`를 읽어보세요.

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
상세 실험 기록은 [`experiments/`](experiments/)를 참고하세요.

| 지표 | 값 | 비고 |
|------|-----|------|
| - | - | - |

## Quickstart

```bash
make setup   # 의존성 설치 (uv sync)
make check   # 품질 게이트: 포맷 → 린트 → 타입 → 테스트 → 아키텍처 → 문서
```

코드 수정 후에는 항상 `make format` → `make check`를 실행합니다.

## 점검

Claude Code를 쓰면 일주일에 한 번 세션 시작 때 훅이 새로 생긴 구조 문제 후보와 문서를 점검할 때를 알립니다 (알릴 것이 없으면 조용합니다). 점검은 요청할 때만 돌고 보고까지만 합니다. 고치는 것은 보고를 보고 고른 항목만 합니다.

- `/structure-check`: 안 쓰는 코드와 커진 함수
- `/docs-check`: 문서 설명이 코드와 다른 곳
- `/decision-check`: 바뀐 결정과 어긋나는 옛 글

## 폴더 구조

```
.
├── src/
│   └── my_project/      # 소스 패키지 (이름 변경). 서비스 코드만 둔다
├── tests/               # 테스트 — 프로그램이 계약대로 동작하는가 (예시: 데이터 계약 검증 패턴)
├── evals/               # 평가 — AI 결과가 요구 품질을 충족하는가 (make check에 넣지 않음)
├── experiments/         # 실험 — 실험 하나가 폴더 하나 (코드 + 기록)
├── scripts/             # 운영 보조 스크립트 (로직은 패키지에 둔다), 문서 검증 도구
├── prompts/             # 프롬프트 버전 스냅샷 (실행 시 읽는 템플릿은 기능 폴더의 prompts/)
├── outputs/             # README에 보여줄 대표 결과 샘플 (대용량 산출물은 gitignore)
├── docs/
│   ├── requirements.md  # 현재 요구사항과 수용 기준
│   ├── design.md        # 현재 구현된 설계
│   ├── adr/             # 중요한 결정과 이유 (README.md: 규칙, template.md: 양식)
│   ├── plans/           # 실행 계획 (README.md: 정책, template.md: 양식)
│   ├── conventions/     # 커밋 컨벤션 등 규칙 문서
│   ├── references/      # 이 구조의 출처가 된 운영 표준
│   ├── INDEX.md         # 문서 색인과 읽기 순서
│   ├── CODEBASE_SANITY.md    # 방법론: 건강한 코드 지형 만들기
│   ├── CODE_CARTOGRAPHY.md   # 방법론: 에이전트용 코드 지도 만들기
│   └── TEMPLATE_GUIDE.md     # 이 템플릿이 왜 이런 구조인지
├── .claude/             # Claude Code 전용 설정
│   ├── rules/GOTCHAS.md # 전역 함정 (매 세션 자동 로드)
│   ├── LEXICON.md       # 도메인 용어집 (필요할 때 읽음)
│   ├── hooks/           # 지도 갱신 확인 Stop 훅, 주간 점검 알림 훅
│   ├── skills/          # 점검 절차: structure-check(안 쓰는·커지는 코드), docs-check(문서와 코드 대조), decision-check(결정과 어긋나는 옛 글)
│   ├── structure-check.json  # 구조 점검에서 뺄 보관 구역
│   └── settings.json    # 훅 등록, 비밀 파일 읽기 차단
├── .github/             # CI(make check), 주간 문서 점검 알림, 이슈·PR 양식
├── secrets/             # (gitignore) 비밀값, 커밋 금지
├── .env.example
├── Makefile             # setup / run / test / format / check 표준 명령
├── pyproject.toml       # 의존성, 도구 설정, import 검사 계약
├── AGENTS.md            # AI 코딩 에이전트 공통 지침
├── CLAUDE.md            # Claude Code용 (AGENTS.md를 불러옴)
├── CLAUDE_MD_DESIGN_GUIDE.md  # 폴더 계층별 CLAUDE.md 설계 일반론 (영문)
├── ARCHITECTURE.md      # 진입점, 코드 배치표, import 방향표
└── README.md            # 이 파일
```

구조와 각 폴더의 역할은 [`ARCHITECTURE.md`](ARCHITECTURE.md)에, 작업 규칙은 [`AGENTS.md`](AGENTS.md)에 기록하고 최신 상태로 유지하세요 (AI 에이전트가 이 파일들을 먼저 읽습니다). 작업은 브랜치에서 하고 PR로 병합합니다.

## 기술 스택

핵심 언어/런타임과 주요 프레임워크·모델만 간단히 나열합니다 (전체 의존성은 `pyproject.toml` 참고).

- Python 3.12+, uv
- {핵심 프레임워크/모델, 예: LangGraph, GPT-4o}

## 아키텍처 다이어그램 (선택)

파이프라인이나 에이전트 간 상호작용이 복잡해서 글로만 설명하기 어렵다면, Mermaid 다이어그램을 추가하세요 (LangGraph 한정이 아니라 구조가 복잡한 경우 일반적으로 권장).

```mermaid
flowchart LR
    A[Input] --> B[처리 단계]
    B --> C[Output]
```

## 어디부터 읽을까

1. 이 README — 개요·현재 결과
2. [`ARCHITECTURE.md`](ARCHITECTURE.md) — 구조와 모듈 경계
3. [`docs/requirements.md`](docs/requirements.md), [`docs/design.md`](docs/design.md) — 요구사항과 현재 설계
4. [`docs/adr/`](docs/adr/) — 중요한 결정과 이유
5. [`experiments/`](experiments/) — 실험 기록
6. [`docs/conventions/`](docs/conventions/) — 커밋 등 작업 규칙

전체 문서 색인은 [`docs/INDEX.md`](docs/INDEX.md)에 있습니다.

## 링크

- 실험 기록: [`experiments/`](experiments/)
- 커밋 컨벤션: [`docs/conventions/commit_message_convention.md`](docs/conventions/commit_message_convention.md)

---

마지막 업데이트: {YYYY-MM-DD} · 담당자: {이름}
