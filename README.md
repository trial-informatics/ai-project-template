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
상세 실험 기록은 [`docs/experiments/`](docs/experiments/)를 참고하세요.

| 지표 | 값 | 비고 |
|------|-----|------|
| - | - | - |

## Quickstart

```bash
make setup   # 의존성 설치 (uv sync)
make check   # 품질 게이트: 포맷 → 린트 → 타입 → 아키텍처 → 테스트
```

코드 수정 후에는 항상 `make format` → `make check`를 실행합니다.

## 폴더 구조

```
.
├── {도메인명}/          # 소스 코드 top-level 패키지 (이름은 자유, 하나만 유지)
│   └── eval/            # (선택) 평가 데이터셋으로 정량 평가하는 코드 — docs/experiments/의 서술형 기록과는 별개
├── scripts/             # 실행 진입점 스크립트 (train.py, infer.py 등 — 패키지 내부 코드와 분리)
├── prompts/             # 사용한 프롬프트 버전 스냅샷 (순번 등으로 이력 추적)
├── outputs/             # README에 보여줄 대표 결과 샘플 (대용량 산출물은 gitignore)
├── tests/               # 테스트 (예시: 데이터 계약 검증 패턴)
├── docs/
│   ├── INDEX.md         # 문서가 많아지면 여기에 읽기 순서 정리 (적을 땐 비워둬도 됨)
│   ├── conventions/     # 커밋 컨벤션 등 규칙 문서
│   ├── experiments/     # 실험 결과 상세 기록 (active/ 진행중, archive/ 과거·보존)
│   ├── CODEBASE_SANITY.md    # 방법론: 건강한 코드 지형 만들기
│   ├── CODE_CARTOGRAPHY.md   # 방법론: 에이전트용 코드 지도 만들기
│   └── TEMPLATE_GUIDE.md
├── .claude/
│   ├── rules/GOTCHAS.md # 전역 함정 (매 세션 자동 로드)
│   ├── ARCHITECTURE.md  # 진입점·의존성 지도 (필요할 때 읽음)
│   ├── LEXICON.md       # 도메인 용어집 (필요할 때 읽음)
│   ├── hooks/           # 지도 갱신 확인 Stop 훅
│   └── settings.json    # 훅 등록
├── secrets/             # (gitignore) 비밀값, 커밋 금지
├── .env.example
├── Makefile             # setup / run / test / format / check 표준 명령
├── CLAUDE.md            # AI 코딩 에이전트용 프로젝트 가이드
└── README.md            # 이 파일
```

세부 구조나 각 폴더의 역할은 [`CLAUDE.md`](CLAUDE.md)에 기록하고 최신 상태로 유지하세요 (AI 에이전트가 이 파일을 우선 참조합니다).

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
2. [`docs/experiments/active/`](docs/experiments/active/) — 지금 유효한 실험 분석
3. [`docs/conventions/`](docs/conventions/) — 커밋 등 작업 규칙
4. [`CLAUDE.md`](CLAUDE.md) — 폴더/아키텍처 상세

문서가 많아지면 [`docs/INDEX.md`](docs/INDEX.md)에 더 상세한 색인을 정리하세요.

## 링크

- 실험 기록: [`docs/experiments/`](docs/experiments/)
- 커밋 컨벤션: [`docs/conventions/commit_message_convention.md`](docs/conventions/commit_message_convention.md)

---

마지막 업데이트: {YYYY-MM-DD} · 담당자: {이름}
