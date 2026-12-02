"""scripts/check_architecture.py 테스트 — import 계약을 켜야 할 시점의 판정."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts import check_architecture
from scripts.check_architecture import main, module_dirs


def make_package(root: Path, *module_names: str) -> None:
    package = root / "src" / "my_project"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    (package / "config.py").touch()  # 폴더가 아닌 모듈은 세지 않는다
    for name in module_names:
        (package / name).mkdir()
        (package / name / "__init__.py").touch()


def test_single_module_folder_is_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\n', encoding="utf-8")
    make_package(tmp_path, "extract")
    assert main([str(tmp_path)]) == 0
    assert "건너뜀" in capsys.readouterr().out


def test_two_module_folders_without_contracts_fail(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """모듈 폴더가 둘 이상인데 계약이 꺼져 있으면 make check가 실패해야 한다."""
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\n', encoding="utf-8")
    make_package(tmp_path, "extract", "ich")
    assert main([str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "extract, ich" in out
    assert "[tool.importlinter]" in out


def test_configured_contracts_run_the_linter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[tool.importlinter]\nroot_package = "my_project"\n', encoding="utf-8"
    )
    make_package(tmp_path, "extract", "ich")
    calls: list[list[str]] = []

    def fake_call(command: list[str], cwd: Path) -> int:
        calls.append(command)
        return 3

    monkeypatch.setattr(check_architecture.subprocess, "call", fake_call)
    assert main([str(tmp_path)]) == 3  # 린터의 종료 코드를 그대로 돌려준다
    assert calls == [["lint-imports"]]


def test_module_dirs_ignores_caches_and_empty_dirs(tmp_path: Path) -> None:
    make_package(tmp_path, "extract")
    (tmp_path / "src" / "my_project" / "__pycache__").mkdir()
    (tmp_path / "src" / "my_project" / "prompts").mkdir()  # .py가 없는 폴더
    assert [p.name for p in module_dirs(tmp_path)] == ["extract"]
