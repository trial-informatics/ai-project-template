# CLAUDE.md

@AGENTS.md

## Claude Code 전용

공통 지침은 위에서 불러온 `AGENTS.md`에 있다. 여기에는 Claude Code에만 해당하는 내용만 적는다.

- `.claude/rules/GOTCHAS.md`는 세션 시작 시 자동 로드된다. `ARCHITECTURE.md`와 `.claude/LEXICON.md`는 자동 로드되지 않으므로 필요할 때 읽는다.
- `.py` 파일을 추가·삭제·이동한 채 작업을 끝내려 하면 Stop 훅(`.claude/hooks/check-architecture-map.sh`)이 `ARCHITECTURE.md` 갱신 여부를 한 번 확인시킨다. 구조 변경이 아니면 그대로 종료해도 된다.
- 하위 폴더에 `CLAUDE.md`가 있으면 그 폴더의 파일을 다룰 때 함께 로드된다. 루트 지침을 반복하지 않고 그 폴더에만 해당하는 내용만 적는다.
