.PHONY: setup test check format

setup:
	uv sync

# run: 실행 진입점을 정한 뒤 아래 주석을 해제하세요. 반드시 `-m` 형태로, 프로젝트 루트에서 실행한다
# (build-system 없는 가상 프로젝트라 `python scripts/x.py` 형태는 최상위 패키지를 import하지 못한다).
# run·eval은 .PHONY에 넣지 않는다 — 주석인 동안 `make run`이 'No rule' 오류로 실패해야 미실행이 성공으로 오인되지 않는다.
# run:
# 	uv run -m scripts.main

# eval: 평가 데이터셋으로 정량 평가 (make check와 분리 — 느리고 비싸고 비결정적). 필요하면 주석 해제.
# eval:
# 	uv run -m {도메인명}.eval.run_eval

test:
	uv run pytest

format:
	uv run ruff format .
	uv run ruff check --fix .

# check: 코드 수정 후 반드시 통과해야 하는 품질 게이트 (포맷 → 린트 → 타입 → [아키텍처] → 테스트).
# 레시피는 sh와 cmd.exe에서 뜻이 같은 명령만 쓴다 (Windows에서 make가 cmd.exe로 실행될 수 있음).
# - 수집된 테스트 0개(pytest exit 5)는 tests/conftest.py가 성공으로 바꾼다
# - tests/conftest.py가 항상 존재하므로 mypy 대상 .py 파일이 0개인 상태는 생기지 않는다
check:
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy .
# 아키텍처 검사: 패키지 안에 계층이 생긴 뒤 pyproject.toml의 [tool.importlinter]와 아래 줄 주석을 해제
#	uv run lint-imports
	uv run pytest
