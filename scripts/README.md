# Scripts

실행 진입점(entry point)만 담는다 — `train.py`, `infer.py`처럼 사람이 직접 실행하는 얇은 스크립트.

- 파이프라인·모델·비즈니스 로직 등 실제 코드는 여기가 아니라 소스 패키지(`src/my_project/`)에 둔다.
- 예외: `validate_docs.py`(ADR 문서 검사)와 `check_architecture.py`(import 계약 검사)는 서비스 로직이 아니라 저장소 자체를 검사하는 도구다. `make check`가 실행한다.
- 이 폴더의 스크립트는 그 패키지를 import해서 실행만 한다. 로직을 이 폴더 안에 직접 작성하지 않는다 — 재사용도 안 되고 테스트하기도 어려워진다.
