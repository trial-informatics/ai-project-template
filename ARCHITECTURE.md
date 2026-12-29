# Architecture (시스템 구조와 모듈 경계)

> ⚠️ **예시 파일** — 아래 내용은 작성 형식을 보여주는 예시다 (도메인: 임상 PDF → ICH E2B(R3) 매핑).
> 프로젝트 시작 시 전부 실제 구조로 교체하라. 아직 구조가 없으면 첫 모듈이 생기는 시점에 채워라.
> 단, 1절의 "문서 검증"·"아키텍처 검사" 행과 5·6절은 예시가 아닌 실제 내용이다.
>
> 이 파일은 자동 로드되지 않는다. `AGENTS.md`가 "탐색 전에 이 파일을 읽어라"고 안내한다.
> **탐색을 시작하기 전에 이 지도를 먼저 읽으면 관련 없는 파일을 여는 토큰 낭비를 줄일 수 있다.**

## 1. 진입점

기능을 추가하거나 버그를 고칠 때 아래 진입점에서 탐색을 시작한다.

| 영역 | 진입점 | 역할 |
|---|---|---|
| PDF 추출 | `src/my_project/extract/` | PDF → 구조화 데이터 추출 |
| ICH 매핑 | `src/my_project/ich/` | 추출 결과 → E2B(R3) element 매핑 |
| 파이프라인 | `src/my_project/pipelines/document_pipeline.py` | 추출 → 매핑의 실행 순서 조정 |
| 조립·실행 | `src/my_project/main.py` | 구체 어댑터를 만들어 기능과 파이프라인에 주입 |
| 평가 | `evals/` | 평가 데이터셋 기반 정량 평가 |
| 실행 스크립트 | `scripts/` | 운영 보조 명령 (로직은 패키지에 둔다) |
| 문서 검증 | `scripts/validate_docs.py` | ADR 번호·상태·대체 관계, 안내 문서(`CLAUDE.md`·`AGENTS.md`·`README.md`)에 적힌 경로, 설계·요구사항의 `Last reviewed` 정적 검증 (`make check`에 포함, 매주 `docs-review-reminder.yml`이 이슈로 알림) |
| 아키텍처 검사 | `scripts/check_architecture.py` | import 계약 실행. 모듈 폴더가 둘 이상인데 계약이 없으면 실패 (`make check`에 포함) |
| 주간 점검 알림 | `.claude/hooks/weekly_check.py` | 일주일에 한 번 새로 생긴 구조 문제 후보와 문서 점검 때를 알린다 (세션 시작 훅) |

## 2. 코드 배치표

같은 종류의 코드가 놓일 자리는 하나다. 표에 없는 종류의 코드가 생기면 임의의 위치에 만들지 말고,
먼저 이 표에 행을 추가한다.

| 코드 종류 | 위치 | 비고 |
|---|---|---|
| 기능의 비즈니스 규칙·처리 로직 | `src/my_project/<기능>/` | 다른 기능 폴더나 `pipelines/`에 두지 않는다 |
| 기능의 입출력 스키마(데이터 계약) | `<기능>/schemas.py` | 스키마가 있을 때의 위치다 |
| 프롬프트 템플릿 (실행 시 읽는 것) | `<기능>/prompts/` | 버전 스냅샷은 최상위 `prompts/` |
| 외부 SDK·API 어댑터 (한 기능만 사용) | `<기능>/providers/` | |
| 외부 SDK·DB·스토리지 어댑터 (둘 이상의 기능이 사용) | `infrastructure/<대상>/` | |
| 기능의 실행 순서·흐름 제어 | `pipelines/` | 비즈니스 규칙을 두지 않는다 |
| 구체 어댑터 생성과 의존성 주입 | `main.py` | |
| 설정 기본값·타입 | `config.py` | 환경 변수·비밀값 접근은 `env.py` |
| 도메인과 무관한 공통 코드 | `shared/` | |

- 외부 SDK·DB 클라이언트를 직접 import하는 코드는 `providers/`와 `infrastructure/`에만 둔다.
- 두 번째 기능이 같은 코드를 필요로 하게 되면 복사하지 않는다. 어댑터는 `infrastructure/`로, 도메인과 무관한
  코드는 `shared/`로 옮긴다. 도메인 로직과 스키마는 주인 기능에 그대로 두고 공개 계약으로 가져다 쓴다.

## 3. import 방향

표에 없는 방향은 금지다. 이 표는 `pyproject.toml`의 `[tool.importlinter]` 계약으로 검사하며,
둘이 어긋나면 검사 설정이 실제 규칙이므로 같은 변경 안에서 맞춘다. 패키지 바로 아래에 새 폴더를 만들면
계약의 층 목록에도 추가해야 `make check`가 통과한다.

| import하는 쪽 | import할 수 있는 대상 | 금지 |
|---|---|---|
| `main.py` (조립부) | 패키지 전체 | 없음 |
| `pipelines/` | 기능의 공개 계약, `shared/`, `config` | `infrastructure/`(구체 어댑터는 조립부가 주입), `main.py` |
| `infrastructure/` | 기능의 공개 계약(스키마·인터페이스), `shared/`, `config` | `pipelines/`, `main.py` |
| 기능 (`extract/`, `ich/`) | 다른 기능의 공개 계약, `shared/`, `config` | `infrastructure/`, `pipelines/`, `main.py`, 다른 기능의 내부 모듈 |
| `shared/` | `config` | 그 외 패키지 내부 전부 |
| 패키지 밖 (`tests/`, `evals/`, `experiments/`, `scripts/`) | 패키지 전체 | 패키지 코드가 이 폴더들을 import하는 것 |

- 기능의 **공개 계약**은 그 기능 패키지의 `__init__.py`가 내보내는 이름이다. `from my_project.extract import ...`
  형태로만 가져오고 하위 모듈을 직접 import하지 않는다. 조립부(`main.py`)만 예외다.
- import 검사는 `import` 문만 본다. import 없이 코드를 복사하거나 위치를 어기는 것은 잡지 못하므로 2절의
  배치표를 함께 지킨다.

## 4. 수정 금지·주의 구역

- `legacy/` — 하위 호환성 전용. 신규 기능 추가 금지, 신규 코드에서 import 금지.
- `prompts/` — 프롬프트 스냅샷 이력. 기존 파일을 수정하지 말고 새 순번으로 추가.
- `docs/adr/` — 승인된 ADR의 본문은 고치지 않는다 (규칙: `docs/adr/README.md`).

## 5. 구조 확장 기준

이 템플릿은 최소 구조로 시작한다. 아래 폴더는 **필요가 생긴 시점에** 만든다. 미리 만들어 둔 빈 폴더는 채워야
할 자리로 오해되어 불필요한 코드를 부른다.

| 필요가 생기는 시점 | 만들 것 |
|---|---|
| 기능의 실행 순서를 조정하는 코드가 생길 때 | `src/my_project/pipelines/` |
| 외부 시스템 연결을 둘 이상의 기능이 쓰게 될 때 | `src/my_project/infrastructure/` |
| 여러 기능에 실제로 공통이고 도메인과 무관한 코드가 생길 때 | `src/my_project/shared/` |
| 여러 기능의 요구사항·설계가 따로 바뀌기 시작할 때 | `docs/requirements/`, `docs/designs/`와 각 색인. 기존 파일의 내용과 링크를 옮기고 원본을 남기지 않는다. 결정 메모는 한 기능의 것이면 그 기능 문서로, 여러 기능에 걸치면 `docs/designs/README.md`의 표로 옮기고, `docs/design.md`를 가리키던 지침도 함께 고친다 |
| 제품의 최초 전달 자료(Handoff)가 있을 때 | `docs/handoff.md` (원본 그대로 보존) |
| 첫 Plan을 만들 때, 처음 완료할 때 | `docs/plans/active/`, `docs/plans/completed/` |
| 유효한 ADR을 찾기 어려워질 때 | `docs/adr/index.md` |
| 문서가 늘어 사람이 무엇을 직접 봐야 할지 모르게 될 때 | `docs/INDEX.md` 맨 위에 "사람이 직접 보는 문서" 몇 개만 두고, 나머지는 "필요할 때만"과 "기록(갱신하지 않음)"으로 나눈다. 직접 보는 문서는 머리말에 `Last reviewed`를 두고 `scripts/validate_docs.py`의 `REVIEWED_DOCS`에 넣는다 |
| 느린 통합·E2E 테스트를 빠른 테스트와 나눠야 할 때 | `tests/unit/`, `tests/integration/`, `tests/e2e/`, `tests/fixtures/` |
| 평가 데이터·지표·기준선이 늘 때 | `evals/datasets/`, `metrics/`, `runners/`, `baselines/`, `reports/` |
| 비밀이 아닌 환경별 설정을 나눠야 할 때 | `configs/` |
| 실제 배포·운영 환경이 생길 때 | `deployment/`, `docs/runbooks/`, 배포용 CI 워크플로 |
| 코드에서 자동 생성하는 스키마·API 자료가 생길 때 | `docs/generated/` (손으로 고치지 않는다) |
| 팀이 반복하는 AI 작업 절차가 생길 때 | `.claude/skills/`에 추가 (점검용 `structure-check`, `docs-check`, `decision-check`는 이미 있다) |

성장한 서비스의 목표 구조는 다음과 같다. 전부 만들 필요는 없고, 위 표의 필요가 생긴 부분만 이 모양으로 늘린다.

```text
.
├── src/my_project/
│   ├── main.py            # 조립부
│   ├── config.py
│   ├── <기능>/            # 기능마다 폴더 하나 (schemas.py, prompts/, providers/는 필요할 때)
│   ├── pipelines/
│   ├── infrastructure/
│   └── shared/
├── tests/                 # unit/ integration/ e2e/ fixtures/
├── evals/                 # datasets/ metrics/ runners/ baselines/ reports/
├── experiments/           # NNN-주제/
├── scripts/
├── configs/
├── deployment/
└── docs/
    ├── requirements/      # 또는 requirements.md
    ├── designs/           # 또는 design.md
    ├── adr/
    ├── plans/             # active/ completed/ tech-debt.md
    ├── runbooks/
    └── generated/
```

## 6. 관련 문서

- 현재 설계: [docs/design.md](docs/design.md) · 요구사항: [docs/requirements.md](docs/requirements.md)
- 중요한 결정과 이유: [docs/adr/](docs/adr/README.md)
- 실행 계획: [docs/plans/](docs/plans/README.md)
