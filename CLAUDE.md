# CLAUDE.md

@AGENTS.md

## Claude Code 전용

공통 지침은 위에서 불러온 `AGENTS.md`에 있다. 여기에는 Claude Code에만 해당하는 내용만 적는다.

- `.claude/rules/GOTCHAS.md`는 세션 시작 시 자동 로드된다. `ARCHITECTURE.md`와 `.claude/LEXICON.md`는 자동 로드되지 않으므로 필요할 때 읽는다.
- `.py` 파일을 추가·삭제·이동한 채 작업을 끝내려 하면 Stop 훅(`.claude/hooks/check-architecture-map.sh`)이 `ARCHITECTURE.md` 갱신 여부를 한 번 확인시킨다. 구조 변경이 아니면 그대로 종료해도 된다.
- 일주일에 한 번 SessionStart 훅(`.claude/hooks/weekly_check.py`)이 새로 생긴 구조 문제 후보와 문서 점검 때를 알린다. 점검은 사용자가 요청할 때만 하고 보고까지만 한다. 고치는 것은 사용자가 고른 항목만 한다.
  - `/decision-check [주제]`: 결정이 뒤집혔거나 Plan이 끝났을 때. 옛 결정이 남은 글을 찾는다. 그런 작업의 보고에는 이 점검을 한 줄로 권한다.
  - `/docs-check [문서]`: 코드가 많이 바뀐 뒤. 문서의 설명이 코드와 다른 곳을 찾는다.
  - `/structure-check`: 안 쓰는 코드와 커진 함수를 찾는다. 보고에서 뺄 보관 구역은 `.claude/structure-check.json`에 적는다.
- 하위 폴더에 `CLAUDE.md`가 있으면 그 폴더의 파일을 다룰 때 함께 로드된다. 루트 지침을 반복하지 않고 그 폴더에만 해당하는 내용만 적는다.
