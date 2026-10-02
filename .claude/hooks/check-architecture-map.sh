#!/usr/bin/env bash
# Stop 훅: 구조 변경 후보(.py 추가/삭제/이동)가 있는데 ARCHITECTURE.md가 안 바뀌었으면
# 종료 전에 한 번 확인을 요구한다. 판단(진짜 구조 변경인가)은 에이전트가 한다.
# 같은 후보 집합에 대해서는 한 번만 묻는다 (.git/arch-check-asked 에 기록; 후보가 사라지면 삭제).
# 작업 트리 기준이므로 커밋까지 마친 변경은 보지 못한다 — 커밋 요청 시에는 CLAUDE.md 지시가 담당한다.
# 수동 테스트: echo '{}' | bash .claude/hooks/check-architecture-map.sh; echo "exit=$?"   (0=통과, 2=확인 요구)
input=$(cat)

# 이 훅이 유발한 재개에서 또 막으면 무한 루프가 되므로 통과
echo "$input" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true' && exit 0

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
export GIT_OPTIONAL_LOCKS=0 # 읽기 전용 훅이 git 인덱스를 다시 쓰지 않게 한다
git_dir=$(git rev-parse --git-dir 2>/dev/null) || exit 0
map=.claude/ARCHITECTURE.md
[ -f "$map" ] || exit 0 # 지도를 쓰지 않는 프로젝트는 검사하지 않는다
state="$git_dir/arch-check-asked"

# 후보: 인덱스(X)나 워크트리(Y)가 추가(A)/삭제(D)/이동(R)/복사(C)이거나 신규(??)인 .py. 내용 수정(M)만은 제외.
# tests/ 는 pathspec으로 제외한다 (경계를 넘는 이동은 git이 A/D로 풀어 보여준다). quotePath=false: 한글·공백 경로를 그대로 출력.
structural=$(git -c core.quotePath=false status --porcelain -uall -- '*.py' ':!tests/' | grep -E '^([ADRC?]|.[ADRC])')
[ -z "$structural" ] && { rm -f "$state"; exit 0; }

# 지도도 함께 수정됐으면 통과
[ -n "$(git status --porcelain -- "$map")" ] && exit 0

# 같은 후보 집합에 대해 이미 물었으면 다시 묻지 않는다 (매 턴 반복 질문 방지)
[ "$(cat "$state" 2>/dev/null)" = "$structural" ] && exit 0
printf '%s\n' "$structural" > "$state"

n=$(printf '%s\n' "$structural" | grep -c '')
echo "구조 변경 후보 감지 (.py 추가/삭제/이동, ${n}건):" >&2
printf '%s\n' "$structural" | head -20 >&2
[ "$n" -gt 20 ] && echo "... 외 $((n - 20))건 — .gitignore에 빠진 폴더(venv/ 등)가 아닌지 확인" >&2
echo "진입점·모듈 구조·의존 방향이 바뀌었다면 ${map}를 갱신하라. 바뀌지 않았다면 그대로 종료해도 된다 (이 집합에 대해 다시 묻지 않는다)." >&2
exit 2
