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
	uv run pytest || test $$? -eq 5
	# 아키텍처 검사: import 계약이 있으면 실행하고, 모듈 폴더가 둘 이상인데 계약이 없으면 실패한다
	uv run python scripts/check_architecture.py
	# 문서 검사: ADR 번호·상태·대체 관계, 안내 문서의 경로, Last reviewed (ADR이 없으면 0개로 통과)
	uv run python scripts/validate_docs.py
