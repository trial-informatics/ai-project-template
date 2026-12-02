# 문서 색인

이 저장소의 문서가 무엇이고 어떤 순서로 읽는지 적는다.

## 프로젝트 문서 (읽기 순서)

1. `README.md` — 프로젝트 개요·현재 결과·실행 방법
2. `AGENTS.md` — AI 코딩 에이전트 공통 지침과 문서 위치
3. `ARCHITECTURE.md` — 진입점, 코드 배치표, import 방향표
4. `docs/requirements.md` → `docs/design.md` — 요구사항과 현재 설계
5. `docs/adr/` — 중요한 결정과 이유 (규칙: `docs/adr/README.md`)
6. `docs/plans/` — 실행 계획 (정책: `docs/plans/README.md`)
7. `experiments/` — 실험 기록 (규칙: `experiments/README.md`) · `evals/` — 평가 (규칙: `evals/README.md`)
8. `docs/conventions/` — 커밋 등 작업 규칙

## 방법론 문서 (읽는 순서 중요: 지형 먼저, 지도 나중)

1. `docs/CODEBASE_SANITY.md` — 건강한 코드 지형 만들기 (make check, 테스트, 데이터 계약, 모듈 경계)
2. `docs/CODE_CARTOGRAPHY.md` — 에이전트용 코드 지도 만들기 (지도 파일, 모듈 CLAUDE.md)

## 템플릿 자체에 대한 문서

- `docs/TEMPLATE_GUIDE.md` — 이 템플릿이 왜 이런 구조인지 (결정과 이유), 새 프로젝트 시작 체크리스트
- `docs/references/development-handoff.md` — 구조의 출처가 된 운영 표준. 운영 규칙의 기준은 위의 각 문서다
