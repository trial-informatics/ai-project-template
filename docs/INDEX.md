# 문서 색인

`docs/` 아래 문서가 늘어나면 이 파일에 무엇이 어디 있는지, 어떤 순서로 읽어야 하는지 적는다.
문서가 몇 개 안 될 때는 이 파일을 굳이 채우지 않아도 된다 — README의 "어디부터 읽을까" 정도로 충분하다.

## 읽기 순서 (예시)

1. `README.md` — 프로젝트 개요·현재 결과
2. `docs/experiments/active/` — 현재 유효한 실험 분석
3. `docs/conventions/` — 커밋 등 작업 규칙
4. `CLAUDE.md` — 폴더/아키텍처 상세, AI 에이전트 참고용

## 방법론 문서 (읽는 순서 중요: 지형 먼저, 지도 나중)

1. `docs/CODEBASE_SANITY.md` — 건강한 코드 지형 만들기 (make check, 테스트, 데이터 계약, 모듈 경계)
2. `docs/CODE_CARTOGRAPHY.md` — 에이전트용 코드 지도 만들기 (.claude/ 지도 파일, 모듈 CLAUDE.md)
