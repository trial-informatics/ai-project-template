"""pytest 공통 설정.

수집된 테스트가 0개일 때(pytest exit 5)를 실패로 치지 않는다 — 예시 테스트를 교체하는 중인
빈 템플릿 상태에서도 `make check`가 통과하게 하기 위함이다. 실제 테스트가 있으면 아무 영향이 없다.
이 파일이 항상 존재하므로 mypy가 검사할 .py 파일이 0개인 상태도 생기지 않는다.
"""

from __future__ import annotations

import pytest


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    # -k/-m 필터로 0개가 선택된 경우(오타 등)는 그대로 실패시킨다
    if (
        exitstatus == pytest.ExitCode.NO_TESTS_COLLECTED
        and not session.config.getoption("keyword")
        and not session.config.getoption("markexpr")
    ):
        session.exitstatus = pytest.ExitCode.OK
