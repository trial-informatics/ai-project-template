# Scripts

실행 진입점(entry point)만 담는다 — `train.py`, `infer.py`처럼 사람이 직접 실행하는 얇은 스크립트.

- 파이프라인·모델·비즈니스 로직 등 실제 코드는 여기가 아니라 top-level 소스 패키지(`{도메인명}/`)에 둔다.
- 이 폴더의 스크립트는 그 패키지를 import해서 실행만 한다. 로직을 이 폴더 안에 직접 작성하지 않는다 — 재사용도 안 되고 테스트하기도 어려워진다.
- 실행은 프로젝트 루트에서 `uv run -m scripts.<이름>` (또는 `make run`). `python scripts/x.py` 형태는 `sys.path[0]`이 `scripts/`가 되어 패키지 import에 실패하고, `PYTHONPATH=.` 접두는 PowerShell/cmd에서 쓸 수 없다.
