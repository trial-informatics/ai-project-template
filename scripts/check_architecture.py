"""아키텍처 검사 진입점 — import 계약을 켜야 할 때 꺼져 있으면 실패시킨다.

사용: uv run python scripts/check_architecture.py [root]   (기본: 현재 디렉터리)

- pyproject.toml에 [tool.importlinter]가 있으면 lint-imports를 실행한다.
- 없는데 src/<패키지>/ 안의 모듈 폴더가 둘 이상이면 실패한다 (계약을 켜야 할 시점이다).
- 없고 모듈 폴더가 하나 이하면 검사할 경계가 없으므로 건너뛴다.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tomllib
from pathlib import Path


def module_dirs(root: Path) -> list[Path]:
    """src/<패키지>/ 바로 아래에서 .py 파일을 가진 폴더."""
    return sorted(
        child
        for child in root.glob("src/*/*/")
        if child.name != "__pycache__" and any(child.rglob("*.py"))
    )


def contracts_configured(root: Path) -> bool:
    with (root / "pyproject.toml").open("rb") as f:
        return bool(tomllib.load(f).get("tool", {}).get("importlinter"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="import 계약 검사")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    root: Path = parser.parse_args(argv).root

    if contracts_configured(root):
        return subprocess.call(["lint-imports"], cwd=root)

    dirs = module_dirs(root)
    if len(dirs) >= 2:
        names = ", ".join(d.name for d in dirs)
        print(f"아키텍처 검사 실패: 모듈 폴더가 {len(dirs)}개({names})인데 import 계약이 없다.")
        print("pyproject.toml의 [tool.importlinter] 주석을 해제하고,")
        print("ARCHITECTURE.md의 import 방향표에 맞춰 폴더를 계약에 적어라.")
        return 1
    print(f"아키텍처 검사: 모듈 폴더 {len(dirs)}개 — 검사할 경계가 없어 건너뜀")
    return 0


if __name__ == "__main__":
    sys.exit(main())
