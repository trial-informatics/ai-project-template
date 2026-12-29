"""주간 점검 훅과 구조 점검 스크립트 테스트 — 임시 git 저장소에서 실제로 돌린다."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

CLAUDE_DIR = Path(__file__).parents[1] / ".claude"
SCAN = CLAUDE_DIR / "skills/structure-check/scripts/scan.py"


def git(root: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", "-C", str(root), *identity, *args], check=True, capture_output=True)


def commit(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-m", name)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init")
    shutil.copytree(CLAUDE_DIR, tmp_path / ".claude")
    commit(tmp_path, "src/app.py", "def used():\n    return 1\n\n\nused()\n")
    return tmp_path


def run_hook(root: Path, entrypoint: str = "cli") -> str:
    """훅이 사용자에게 보이는 알림. 조용하면 빈 문자열."""
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(root), "CLAUDE_CODE_ENTRYPOINT": entrypoint}
    hook = root / ".claude/hooks/weekly_check.py"
    done = subprocess.run(
        [sys.executable, str(hook)], env=env, capture_output=True, encoding="utf-8", check=True
    )
    return json.loads(done.stdout)["systemMessage"] if done.stdout else ""


def pass_days(root: Path, days: int) -> None:
    path = root / ".git/weekly-check.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state["checked_at"] = (datetime.now(UTC) - timedelta(days=days)).isoformat()
    path.write_text(json.dumps(state), encoding="utf-8")


def test_only_new_candidates_are_reported_weekly(repo: Path) -> None:
    assert run_hook(repo) == ""  # 문제가 없으면 조용하다

    commit(repo, "src/old.py", "def dead():\n    return 1\n")
    pass_days(repo, 6)
    assert run_hook(repo) == ""  # 아직 일주일이 안 됐다
    pass_days(repo, 8)
    message = run_hook(repo)
    assert "src/old.py::dead" in message
    assert "커밋이 1개" in message and "/docs-check" in message

    # 줄 번호만 바뀐 같은 후보는 다시 알리지 않는다
    commit(repo, "src/old.py", "# 설명\n\n\ndef dead():\n    return 1\n")
    pass_days(repo, 8)
    assert "dead" not in run_hook(repo)


def test_decision_check_is_suggested_only_when_decision_docs_change(repo: Path) -> None:
    run_hook(repo)
    commit(repo, "docs/plans/active/PLAN-0001.md", "진행 기록\n")
    pass_days(repo, 8)
    assert run_hook(repo) == ""  # 계획서는 거의 늘 바뀌므로 알리지 않는다

    commit(repo, "docs/design.md", "결정 메모\n")
    pass_days(repo, 8)
    assert "/decision-check" in run_hook(repo)


def test_automated_run_does_not_use_up_the_weekly_notice(repo: Path) -> None:
    commit(repo, "src/old.py", "def dead():\n    return 1\n")
    assert run_hook(repo, entrypoint="sdk-cli") == ""
    assert "dead" in run_hook(repo)


def test_broken_files_do_not_stop_the_session(repo: Path) -> None:
    (repo / ".git/weekly-check.json").write_text("{깨짐", encoding="utf-8")
    (repo / ".claude/structure-check.json").write_text("{깨짐", encoding="utf-8")
    assert "끝내지 못했습니다" in run_hook(repo)
    assert run_hook(repo) == ""  # 세션마다 되풀이하지 않는다


def test_outside_git_is_silent(tmp_path: Path) -> None:
    shutil.copytree(CLAUDE_DIR, tmp_path / ".claude")
    assert run_hook(tmp_path) == ""


def test_scan_matches_functions_by_module_not_by_name(tmp_path: Path) -> None:
    git(tmp_path, "init")
    commit(tmp_path, "src/pkg/a.py", "def flag():\n    return 1\n\n\ndef kept():\n    return 2\n")
    commit(tmp_path, "src/pkg/b.py", '"""kept를 설명하는 글."""\n\n\ndef flag():\n    return 1\n')
    commit(tmp_path, "src/old_flow/c.py", "def unused_there():\n    return flag\n")
    commit(tmp_path, "tests/test_a.py", "from src.pkg import a\n\nassert a.flag() == 1\n")
    commit(tmp_path, ".claude/structure-check.json", '{"skip": ["src/old_flow"]}')
    done = subprocess.run(
        [sys.executable, str(SCAN), str(tmp_path), "--json"],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    result = json.loads(done.stdout)
    assert result["tests_only"] == {"src/pkg/a.py::flag": 2}
    assert result["unused"] == {"src/pkg/a.py::kept": 2, "src/pkg/b.py::flag": 2}
