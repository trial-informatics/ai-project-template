.PHONY: setup run test check format

setup:
	uv sync

# run: 실행 진입점을 정한 뒤 아래 주석을 해제하세요.
# run:
# 	uv run python scripts/main.py

test:
	uv run pytest || test $$? -eq 5

format:
	uv run ruff format .
	uv run ruff check --fix .

# check: 코드 수정 후 반드시 통과해야 하는 품질 게이트.
# - mypy는 .py 파일이 하나도 없으면 건너뛴다 (빈 템플릿 상태 대응)
# - pytest의 exit 5(수집된 테스트 0개)는 실패로 치지 않는다
check:
	uv run ruff format --check .
	uv run ruff check .
	@if find . -name '*.py' -not -path './.venv/*' | grep -q .; then uv run mypy .; else echo "mypy: .py 파일 없음, 건너뜀"; fi
	# 아키텍처 검사: 소스 패키지 생성 후 pyproject.toml의 [tool.importlinter]와 아래 주석을 해제
	# uv run lint-imports
	uv run pytest || test $$? -eq 5
