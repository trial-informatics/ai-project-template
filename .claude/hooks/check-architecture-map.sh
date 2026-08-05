#!/usr/bin/env bash
# Stop 훅: 구조 변경 후보(.py 추가/삭제/이동)가 있는데 ARCHITECTURE.md가 안 바뀌었으면
# 종료 전에 한 번 확인을 요구한다. 판단(진짜 구조 변경인가)은 에이전트가 한다.
input=$(cat)

# 이 훅이 유발한 재개에서 또 막으면 무한 루프가 되므로 통과
echo "$input" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true' && exit 0

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0

# 추가(A)/삭제(D)/이동(R)/신규(??)인 .py 파일만 구조 변경 후보로 본다. tests/는 제외.
structural=$(git status --porcelain -uall | grep -E '^([ADR?][ADR? ]|[ ][ADR])' | grep '\.py$' | grep -v ' tests/' || true)
[ -z "$structural" ] && exit 0

# 지도도 함께 수정됐으면 통과
git status --porcelain | grep -q 'ARCHITECTURE.md' && exit 0

echo "구조 변경 후보 감지 (.py 추가/삭제/이동):" >&2
echo "$structural" >&2
echo "진입점·모듈 구조·의존 방향이 바뀌었다면 .claude/ARCHITECTURE.md를 갱신하라. 바뀌지 않았다면 그대로 종료해도 된다." >&2
exit 2
