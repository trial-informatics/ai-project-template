"""SessionStart 훅: 일주일에 한 번, 지난번 뒤로 새로 생긴 구조 문제 후보와 문서 점검 때를 알린다.

알리기만 한다. 점검은 사용자가 요청하면 structure-check, docs-check,
decision-check 스킬이 한다.
AI를 부르지 않는다. 기록은 .git/ 안에 두므로 커밋되지 않고, 알림은 사람마다 따로 온다.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

INTERVAL = timedelta(days=7)
SCAN_TIMEOUT = 50  # 초. settings.json의 훅 timeout(60)보다 짧게 둔다
REGROWTH = 1.3  # 이미 알린 함수도 그때보다 이만큼 커지면 다시 알린다
SHOWN = 3  # 검사마다 이름을 보여 줄 후보 수
STATE_NAME = "weekly-check.json"
# 결정을 적는 문서. 계획서는 거의 모든 커밋에서 바뀌어 넣지 않는다
DECISION_DOCS = ("docs/design.md", "docs/designs", "docs/adr")
LABELS = {
    "unused": "부르는 곳이 없는 함수",
    "tests_only": "테스트만 부르는 함수",
    "growing": "계속 커지는 함수",
    "identical": "본문이 같은 함수",
}
FOR_CLAUDE = (
    "위 내용은 주간 점검 알림이다. 첫 답변 끝에 한두 줄로 사용자에게 전한다. "
    "후보일 뿐 문제로 확인된 것이 아니다. "
    "사용자가 요청하기 전에는 점검을 실행하거나 코드를 고치지 않는다."
)


def git(root: Path, *args: str) -> str:
    cmd = ["git", "--no-optional-locks", "-C", str(root), *args]
    done = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    return done.stdout.strip() if done.returncode == 0 else ""


def load_state(path: Path) -> dict:
    """기록이 없거나 깨졌으면 처음 도는 것으로 본다."""
    try:
        state = json.loads(path.read_text("utf-8"))
        datetime.fromisoformat(state["checked_at"])
        return state
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def scan(script: Path, root: Path) -> dict[str, dict[str, int]] | None:
    try:
        done = subprocess.run(
            [sys.executable, str(script), str(root), "--json"],
            capture_output=True,
            encoding="utf-8",
            timeout=SCAN_TIMEOUT,
        )
        return json.loads(done.stdout)
    except (subprocess.TimeoutExpired, ValueError):
        return None


def split_new(found: dict, seen: dict) -> tuple[dict[str, list[str]], dict]:
    """(새 후보, 다음에 비교할 기록). 줄어든 뒤 다시 생긴 후보는 새것으로 본다."""
    new: dict[str, list[str]] = {}
    keep: dict[str, dict[str, int]] = {}
    for kind, items in found.items():
        old = seen.get(kind, {})
        keep[kind] = {}
        for key, size in items.items():
            regrown = kind == "growing" and key in old and size >= old[key] * REGROWTH
            if key not in old or regrown:
                new.setdefault(kind, []).append(key)
                keep[kind][key] = size
            else:
                keep[kind][key] = old[key]
    return new, keep


def structure_lines(new: dict[str, list[str]]) -> list[str]:
    lines = []
    for kind, label in LABELS.items():
        keys = new.get(kind, [])
        if keys:
            more = f" 외 {len(keys) - SHOWN}개" if len(keys) > SHOWN else ""
            lines.append(f"- {label} {len(keys)}개: {', '.join(keys[:SHOWN])}{more}")
    if lines:
        lines.insert(0, "[주간 점검] 새로 생긴 구조 문제 후보가 있습니다.")
        lines.append("  확인하려면: /structure-check")
    return lines


def check(root: Path, state_path: Path) -> list[str]:
    state = load_state(state_path)
    now = datetime.now(timezone.utc)  # noqa: UP017 - 훅은 시스템 python3(3.9 이상)로 돈다
    if state and now - datetime.fromisoformat(state["checked_at"]) < INTERVAL:
        return []
    head = git(root, "rev-parse", "HEAD")
    new_state = {**state, "checked_at": now.isoformat(), "commit": head}
    # 도중에 끊겨도 세션마다 다시 기다리지 않도록 먼저 적는다
    state_path.write_text(json.dumps(new_state, ensure_ascii=False), "utf-8")

    lines: list[str] = []
    skills = root / ".claude/skills"
    script = skills / "structure-check/scripts/scan.py"
    if script.is_file():
        found = scan(script, root)
        if found is None:
            lines.append("[주간 점검] 구조 점검을 끝내지 못했습니다. 직접 보려면: /structure-check")
        else:
            new, new_state["seen"] = split_new(found, state.get("seen", {}))
            lines += structure_lines(new)
            state_path.write_text(json.dumps(new_state, ensure_ascii=False), "utf-8")
    if state.get("commit") and (skills / "docs-check/SKILL.md").is_file():
        changed = git(root, "rev-list", "--count", f"{state['commit']}..HEAD", "--", "*.py")
        if changed not in ("", "0"):
            lines.append(f"[주간 점검] 지난 알림 뒤 코드를 고친 커밋이 {changed}개 있습니다.")
            lines.append("  설계 문서가 아직 맞는지 확인하려면: /docs-check")
    if state.get("commit") and (skills / "decision-check/SKILL.md").is_file():
        changed = git(root, "rev-list", "--count", f"{state['commit']}..HEAD", "--", *DECISION_DOCS)
        if changed not in ("", "0"):
            lines.append(f"[주간 점검] 결정을 적는 문서를 고친 커밋이 {changed}개 있습니다.")
            lines.append("  옛 결정이 다른 문서에 남았는지 확인하려면: /decision-check")
    return lines


def main() -> None:
    # `claude -p` 같은 자동 실행은 알림을 볼 사람이 없으므로 이번 주 알림을 쓰지 않는다
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "sdk-cli":
        return
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()
    git_dir = git(root, "rev-parse", "--git-common-dir")
    if not git_dir:
        return
    lines = check(root, root / git_dir / STATE_NAME)
    if lines:
        text = "\n".join(lines)
        output = {
            "systemMessage": text,
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": f"{text}\n\n{FOR_CLAUDE}",
            },
        }
        print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
