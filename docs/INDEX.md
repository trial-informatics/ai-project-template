# 문서 색인

## 프로젝트 문서 (프로젝트에서 채워 넣는다)

- `README.md` — 개요·현재 결과 (가장 먼저)
- `docs/experiments/active/` — 지금 유효한 실험 분석 / `archive/` — 지나간 탐색·실패한 접근 (보존)
- `outputs/` — README용 대표 결과 샘플

## 템플릿 방법론·규칙 (유지한다)

- `CLAUDE.md` — AI 에이전트 규칙·폴더 역할·완료 기준 (구조 지도는 `.claude/ARCHITECTURE.md`)
- `docs/conventions/commit_message_convention.md` — 커밋 메시지 형식
- `docs/experiments/README.md` — 실험 기록 작성 규칙 (active/archive)
- `docs/TEMPLATE_GUIDE.md` — 템플릿 설계 결정(ADR)과 새 프로젝트 시작 체크리스트
- 방법론 (읽는 순서 중요: 지형 먼저, 지도 나중)
  1. `docs/CODEBASE_SANITY.md` — 건강한 코드 지형 만들기 (make check, 테스트, 데이터 계약, 모듈 경계)
  2. `docs/CODE_CARTOGRAPHY.md` — 에이전트용 코드 지도 만들기 (.claude/ 지도 파일, 모듈 CLAUDE.md)
- `docs/CLAUDE_MD_DESIGN_GUIDE.md` — (참고, 영문) CLAUDE.md 계층 설계 일반론. 이 템플릿의 적용 체계와 다르면 CODE_CARTOGRAPHY가 우선

문서가 늘어나면 여기에 무엇이 어디 있고 어떤 순서로 읽어야 하는지 계속 적는다.
