# AI 프로젝트 템플릿 방향성

이 템플릿이 왜 이런 구조인지, 어떤 전제 위에 서 있는지 기록한다. 구조를 바꾸고 싶다면 먼저 이 문서를 읽고 전제가 여전히 맞는지 확인한다.

## 전제

- 팀은 **AI 엔지니어팀**이며, 협업(공동 작업)보다는 **각자가 자신의 프로젝트를 단독으로 맡아 처음부터 끝까지 진행/완료**하는 구조다.
- 리뷰어가 상시 붙지 않는다. 품질의 안전장치는 (1) 본인 습관, (2) AI 코딩 에이전트가 따르는 규칙, (3) CI다.
- 결과물은 시각적으로 잘 보여야 한다 — README만 봐도 무엇을 했고 결과가 어땠는지 파악 가능해야 한다.

## 결정과 이유

### 1. 별도 template repository로 배포
GitHub의 "Use this template" 기능으로 새 프로젝트 생성 시 구조를 그대로 복제한다. 조직 표준 문서 저장소가 아니라 실제로 써먹을 수 있는 스타터로 만든다.

### 2. 브랜치 전략: main 직접 커밋
단독 담당 프로젝트에서는 PR 리뷰 오버헤드가 실익이 적다. 대신 [커밋 메시지 컨벤션](conventions/commit_message_convention.md)을 엄격히 지켜 히스토리를 대체 문서로 쓴다.

> **개정 (2026-12)**: 브랜치에서 작업하고 PR로 병합하는 방식으로 바꾼다 (결정 28). 커밋 메시지 컨벤션은 그대로 유지한다.

### 3. README 3단 구조
- **메인 README**: 개요 + 상태 배지 + 결과 요약 + 시각화 (한눈에 파악용)
- **`docs/experiments/`**: 상세 실험 기록 (근거 자료)
- **`CLAUDE.md`**: 폴더 구조·아키텍처 설명 (AI 에이전트가 탐색하는 지도)

세 층을 분리해서, 사람은 README만 봐도 되고 AI는 CLAUDE.md를 따라가면 되도록 한다.

> **개정 (2026-12)**: 실험 기록은 `experiments/`(결정 29)로, AI용 지침과 지도는 `AGENTS.md`와 `ARCHITECTURE.md`(결정 26)로 옮겼다. 사람용 요약과 근거 자료, AI용 지도를 나누는 원칙은 그대로다.

### 4. 폴더 구조는 공통 톱레벨만 강제
`docs/`, `tests/`, `secrets/`(gitignore), `CLAUDE.md`, `README.md`는 표준화하되, 소스 코드 폴더 이름은 강제하지 않는다 (`src/` 강제는 Python 도메인 패키지 관행과 맞지 않음). 규칙은 하나뿐이다: **소스 코드는 하나의 top-level 패키지 폴더에 모은다.**

> **개정 (2026-12)**: 소스 패키지를 `src/` 아래에 둔다 (결정 27). 패키지 이름을 강제하지 않는 점과 패키지를 하나로 유지하는 규칙은 그대로다.

### 5. CLAUDE.md 기본 양식 포함
리뷰어가 없는 구조이므로, AI 에이전트가 지키는 규칙(Karpathy 원칙, TDD 기준, secrets 접근 금지)을 프로젝트 시작 시점부터 표준화해 최소 품질 바닥선과 인수인계 가능성을 확보한다. 개인 글로벌 CLAUDE.md(`~/.claude/CLAUDE.md`)와는 계층이 다르며 서로 겹치지 않는다.

> **개정 (2026-12)**: 도구 공통 지침은 `AGENTS.md`에 두고 `CLAUDE.md`는 그것을 불러온다 (결정 26).

### 6. 프로젝트 상태는 README 배지로만 관리
별도 대시보드 없이 README 상단 배지(Active/Maintenance/Archived)로 충분하다. 관리 부담을 늘리지 않는다.

### 7. 이슈 템플릿만 포함, PR 템플릿 없음
main 직접 커밋이 기본이라 PR 템플릿은 불필요하다. 이슈 템플릿은 본인이 할 일·버그를 남겨 추적하는 용도로 유지한다.

> **개정 (2026-12)**: PR이 기본 경로가 되었으므로 `.github/pull_request_template.md`를 추가한다 (결정 28).

### 8. 문서 언어: 한국어 기본, 코드/식별자는 영어
팀 내부 소통 속도를 우선한다.

### 9. 기술스택: Python 3.12+ / uv 고정
AI 엔지니어팀 작업 대부분이 Python이므로 `pyproject.toml`/`uv.lock` 기반으로 통일한다.

### 10. CI는 강제하지 않되 기본 워크플로우로 포함, 커밋 컨벤션도 강제하지 않음
리뷰가 없는 구조라 CI가 유용한 안전장치이긴 하지만, 단독 프로젝트 성격상 강제하지는 않는다. 템플릿에는 lint+test 기본 워크플로우(`.github/workflows/ci.yml`)를 예시로 포함해두고, 필요 없으면 지우거나 바꿔도 된다. 커밋 메시지 형식도 마찬가지로 hook으로 강제하지 않고 문서 안내로만 둔다.

> **개정 (2026-08, 결정 17과 함께)**: 로컬 `make check` 통과는 커밋의 **필수 게이트**로 격상한다.
> CI는 여전히 hook으로 강제하지 않되 "백스톱" 역할로 재정의 — 깨끗한 환경에서의 의존성 검증과,
> 로컬 게이트를 건너뛴 경우의 사후 검출을 담당한다. 커밋 컨벤션은 기존대로 권장에 머문다.
> `make check`도 git hook으로 물리 강제하지 않는다 (강제 계층: CLAUDE.md 지시 + CI 백스톱).

### 11. `docs/experiments/`는 `active/` `archive/`로 이원화
`/home/wonjun/db_mapping` 프로젝트에서 검증된 패턴. "지금 유효한 정제된 분석"과 "지나간 탐색·실패한 접근"을 선명히 나누고, 후자를 지우지 않고 보존해 나중에 "왜 그 방법을 버렸는지" 되짚을 근거로 남긴다.

> **개정 (2026-12)**: `docs/experiments/`를 없애고 실험 하나를 폴더 하나(`experiments/NNN-주제/`)로 관리한다 (결정 29). 지난 실험과 실패한 접근을 지우지 않고 보존하는 원칙은 `experiments/README.md`에 남겼다.

### 12. README에 "어디부터 읽을까" 섹션, `docs/INDEX.md` 상시 포함
단독 담당 구조에서는 인수인계·재진입(오랜만에 돌아온 본인 포함)이 잦다. 문서가 몇 개 안 될 땐 README 섹션만으로 충분하고, 늘어나면 `docs/INDEX.md`에 읽기 순서를 정리한다. 파일은 미리 스캐폴드해두되 강제로 채우지 않는다.

### 13. `outputs/`, `scripts/` 폴더 포함
- `outputs/` — README에 보여줄 대표 결과 샘플 전용 폴더. "시각적으로 잘 보여야 한다"는 목표를 코드 산출물 측면에서 충족한다. 대용량 생성물은 여기 두지 않고 gitignore 처리.
- `scripts/` — 임포트되는 라이브러리 코드(top-level 패키지)와 실행 진입점(`train.py`, `infer.py` 등)을 분리한다.

### 14. `eval`은 소스 패키지 내부, `docs/experiments/`와 별도 개념
평가 데이터셋으로 정량 평가를 수행하는 **코드**(`{도메인명}/eval/`)와, 무엇을 왜 시도했는지 적는 **서술형 기록**(`docs/experiments/`)은 성격이 다르다. 소스 패키지 이름을 강제하지 않으므로(결정 4) `eval/`은 실제 폴더를 스캐폴드하지 않고 `CLAUDE.md`에 컨벤션으로만 명시한다.

> **개정 (2026-12)**: 평가 코드를 패키지 밖 최상위 `evals/`로 옮긴다 (결정 29).

### 15. `prompts/` 폴더를 코어로 격상
LLM 프롬프트를 다루지 않는 프로젝트도 있지만, AI 엔지니어팀 프로젝트 대부분이 프롬프트를 반복 튜닝하므로 `outputs/`, `scripts/`와 동급의 기본 스캐폴드로 포함한다. 파일 네이밍 규칙(순번 등)은 프로젝트마다 다를 수 있어 템플릿 레벨에서 강제하지 않고 `prompts/README.md`에 "하나를 정해 일관되게 쓰라"는 가이드만 남긴다.

### 16. 실험 코드는 제품화 시 그대로 승격하지 않고 재작성
실험 중에는 다양한 시도를 붙였다 뗐다 하며 코드가 지저분해지기 마련이다. 제품화 시점에는 이 실험 코드를 복사·수정해 쓰지 않고, 최소 구현·최고 효율만 남겨 처음부터 재작성한다. Fred Brooks의 "Plan to Throw One Away"(첫 시스템은 파일럿이고 교훈을 바탕으로 다시 설계해야 한다)와, ML 엔지니어링에서 research code와 production code를 별개로 취급하는 통상적 관행과 같은 맥락이다. 이 원칙은 코딩 습관이므로 폴더 구조를 강제하지 않는다 — `CLAUDE.md` 공통 개발 원칙 참고.

### 17. 실행·검증 표준화: Makefile + `make check` 필수 게이트
`make setup / run / test / format / check` 표준 명령을 도입한다. `make check`(포맷→린트→타입→아키텍처→테스트)는 코드 수정 후 커밋 전 필수 게이트이며, AI 에이전트의 완료 기준이다(CLAUDE.md에 명시). 완료 조건: **클론 직후 `make setup && make check`가 통과해야 한다** — 이를 위해 빈 템플릿 상태의 함정 3개를 처리했다(테스트 0개 시 pytest exit 5 허용, `.py` 0개 시 mypy 건너뜀, import-linter는 주석 스캐폴드). 위험한 변경(대규모 리팩터링, 스키마 마이그레이션)만 브랜치→CI 확인→머지를 쓴다(결정 2의 main 직접 커밋은 유지). 방법론 상세: `docs/CODEBASE_SANITY.md`.

> **개정 (2026-12)**: `make check`에 문서 검사가 추가되어 순서는 포맷→린트→타입→테스트→아키텍처→문서다. 모든 변경을 브랜치와 PR로 병합한다 (결정 28).

### 18. pytest 채택 (unittest에서 이행) + 빌드 설정 수정
`pytest.raises`·fixture가 데이터 계약 테스트에 잘 맞고, 방법론 문서 예시가 모두 pytest 전제라 이행한다. 같은 작업에서 기존 템플릿의 두 가지 클론 직후 고장을 수정했다: `name = "{project-name}"`은 TOML 파싱부터 실패하므로 유효한 플레이스홀더(`my-project` + TODO 주석)로 교체, hatchling build-system은 패키지 폴더가 없으면 `uv sync`가 깨지므로 제거(virtual project — AI팀 프로젝트는 wheel 빌드가 필요 없고, 필요해지면 그때 추가).

> **개정 (2026-12)**: `src/` 구조를 위해 빌드 설정(hatchling)을 되살린다 (결정 27). 빈 템플릿에서 `uv sync`가 깨지던 문제는 `src/my_project/__init__.py`를 미리 넣어 해결했다.

### 19. 데이터 계약: pydantic 기본 포함, 원칙은 "경계에서 검증"만 강제
외부 입력(AI 모델 응답, 외부 API, 파일)은 내부 로직에 넘기기 전에 pydantic 모델로 검증한다 — 이 원칙만 CLAUDE.md 컨벤션으로 넣는다. Request/Response/Domain/Persistence 4종 모델 분리는 단일 파이프라인 솔로 프로젝트엔 과할 수 있어 강제하지 않고 `docs/CODEBASE_SANITY.md`에 선택 패턴으로만 서술한다. `tests/test_data_contract_example.py`가 패턴 데모 겸 클론 직후 `make check` 통과를 담보한다(교체 대상 예시 파일).

### 20. 아키텍처 경계: import-linter 기본 포함 (주석 스캐폴드)
"문서 스코프와 실제 의존성 차단은 별개 문제"이므로 인지적 경계(지도 문서)만으로는 부족하고 기계적 경계가 필요하다. import-linter를 dev 의존성으로 포함하되, 계약은 패키지 이름에 의존하므로(결정 4: 이름 자유) `pyproject.toml`에 주석 스캐폴드로 배포하고 소스 패키지 생성 시 활성화한다(체크리스트 항목). 실사용자가 필요 없다고 판단하면 빼면 된다 — 템플릿은 미리 걸러주지 않고 판단 재료를 제공한다.

> **개정 (2026-12)**: 주석 스캐폴드를 계층 방향, 공개 계약, 외부 SDK 위치를 검사하는 계약으로 넓혔다 (결정 31).

### 21. 코드 지도: GOTCHAS는 상시 로드, ARCHITECTURE·LEXICON은 포인터
배치 원칙 — **필요한 순간을 AI가 스스로 알 수 없는 것(함정, unknown unknown)은 상시 로드, 스스로 알 수 있는 것(구조·용어 질문, known unknown)은 포인터**. Claude Code의 검증된 메커니즘상 `.claude/rules/`의 frontmatter 없는 파일은 세션 시작 시 자동 로드되므로 GOTCHAS.md만 거기 두고, ARCHITECTURE.md·LEXICON.md는 `.claude/` 직하에 두어 루트 CLAUDE.md의 안내를 보고 필요할 때 읽게 한다. 세 파일 모두 **빈 껍데기가 아니라 예시(임상 PDF→ICH 매핑, db_mapping/ocr 실사례 도메인)로 채워 배포**한다 — 빈 지도는 채워지지 않은 채 방치되고, 예시는 형식을 가르친다. 각 파일 상단의 경고 블록이 교체·삭제를 안내한다. 방법론 상세: `docs/CODE_CARTOGRAPHY.md`.

> **개정 (2026-12)**: `ARCHITECTURE.md`를 `.claude/`에서 저장소 루트로 옮겼다 (결정 26). 상시 로드와 포인터를 나누는 원칙은 그대로다.

### 22. 모듈별 CLAUDE.md는 조건부 (결정 4 유지)
단일 top-level 패키지 기본 구조에서는 루트 CLAUDE.md 하나로 시작한다. 독립 책임·별도 의존성 규칙·반복되는 특수 실수·별도 검증 절차를 가진 서브모듈이 분화되면 그 폴더에 CLAUDE.md를 추가한다(하위 폴더 CLAUDE.md는 해당 폴더 파일 작업 시 자동 로드됨 — 공식 문서로 검증). 작성 양식은 `docs/CODE_CARTOGRAPHY.md` 4절.

### 23. AI Readiness 건강도 검사는 템플릿 범위 외 — skill로 구현 예정
강의 3부의 루브릭 채점·HTML 대시보드·크론잡·자동 개선 PR은 템플릿에 파일로 넣지 않는다. 프로젝트마다 반복 설치할 성격이 아니라 **한 번 만들어 모든 프로젝트에 적용하는 도구**이므로 Claude Code skill로 구현하는 것이 맞다(추후 별도 작업). 여기 기록만 남긴다.

### 24. 지도 갱신 보장: CLAUDE.md 지시 + Stop 훅 (확인 강제, 갱신 강제 아님)
"이 변경이 아키텍처를 바꿨는가?"는 판단 문제라 훅으로 완전 강제하면 오탐(모든 편집마다 지도 수정 요구) 아니면 누락이 된다. 대신 결정적으로 감지 가능한 신호 — `tests/` 제외 `.py` 파일의 추가·삭제·이동 — 가 있는데 `ARCHITECTURE.md`가 안 바뀐 채 작업을 끝내려 하면 Stop 훅(`.claude/hooks/check-architecture-map.sh`, `.claude/settings.json`에 등록)이 종료를 한 번 막고 갱신 여부를 확인시킨다. 구조 변경이 아니라고 판단하면 에이전트는 그대로 종료할 수 있다(무한 루프는 `stop_hook_active` 가드로 방지). 함수 내부 수정(M)은 감지하지 않는다 — 지도에 안정적인 정보만 적는 원칙(결정 21)과 짝을 이룬다.

> **개정 (2026-12)**: 훅이 확인하는 지도 파일은 루트의 `ARCHITECTURE.md`다 (결정 26).

### 25. 운영 표준(핸드오프)을 반영한다 — 기준은 폴더 문서, 핸드오프는 출처
`docs/references/development-handoff.md`의 운영 표준을 템플릿에 반영했다. 템플릿이 이미 갖춘 것(`make check`, 데이터 계약, 지도 파일, 훅)은 유지하고 없던 것(요구사항·설계 문서의 자리, ADR, Plan, 코드 배치표와 import 방향표)을 채웠다. 같은 규칙을 두 곳에 두지 않기 위해 **운영 규칙의 기준은 각 폴더의 문서**(`AGENTS.md`, `ARCHITECTURE.md`, `docs/adr/README.md`, `docs/plans/README.md`, `evals/README.md`, `experiments/README.md`)로 하고, 핸드오프는 출처로만 보관한다. 둘이 다르면 폴더 문서가 우선한다.

핸드오프와 다르게 둔 것:
- 지침과 문서는 한국어로 쓴다 (결정 8).
- 최상위 `prompts/`(버전 스냅샷)와 `outputs/`(대표 결과 샘플)를 유지한다 (결정 13, 15). 실행 시 읽는 프롬프트 템플릿은 핸드오프대로 기능 폴더의 `prompts/`에 둔다.
- 용어집과 전역 함정은 `.claude/LEXICON.md`, `.claude/rules/GOTCHAS.md`에 둔다 (결정 21).
- `make lint`, `make typecheck`를 따로 두지 않고 `make format`과 `make check`로 묶는다 (결정 17).
- `docs/handoff.md`(제품의 최초 전달 자료), `docs/plans/active/` 등은 미리 만들지 않고 필요할 때 만든다.

### 26. 공통 지침은 `AGENTS.md`, 구조 지도는 루트 `ARCHITECTURE.md`
Claude Code 외의 도구(Codex 등)도 같은 규칙을 읽도록 공통 지침을 `AGENTS.md`에 한 번만 쓰고, `CLAUDE.md`는 `@AGENTS.md`로 그것을 불러온 뒤 Claude Code 전용 내용만 덧붙인다. 같은 이유로 구조 지도를 특정 도구의 폴더(`.claude/`)에서 루트의 `ARCHITECTURE.md`로 옮겼다. 훅과 자동 로드 같은 Claude Code 전용 장치는 `.claude/`에 남긴다.

### 27. 소스 패키지는 `src/` 아래에 둔다
`src/` 안에는 서비스 코드만 두고, `tests/`·`evals/`·`experiments/`·`scripts/`는 밖에서 패키지를 import한다. 이를 위해 빌드 설정을 되살려 `uv sync`가 패키지를 편집 가능 모드로 설치하게 했다. 템플릿은 `src/my_project/__init__.py`를 자리표시로 배포하므로 클론 직후에도 `make setup && make check`가 통과한다. 프로젝트 시작 시 `pyproject.toml`의 `name`과 폴더 이름을 함께 바꾼다.

### 28. 브랜치에서 작업하고 PR로 병합한다
리뷰어가 없는 단독 프로젝트라도 PR을 쓰면 검사에 실패한 변경이 main에 들어가지 못하고, AI 에이전트가 만든 변경을 병합 전에 한 번 확인하는 지점이 생긴다. main 직접 커밋에서는 CI가 사후에 알려 줄 뿐이었다. **main 보호 설정(PR 필수, CI 통과 필수)은 GitHub 저장소 설정이라 템플릿에서 복사되지 않는다** — 새 저장소마다 직접 켠다 (체크리스트 항목).

### 29. 평가와 실험은 최상위 `evals/`, `experiments/`
`src/`에 서비스 코드만 두기로 했으므로(결정 27) 평가 코드를 패키지 밖 `evals/`로 옮긴다. 실험은 하나가 폴더 하나(`experiments/NNN-주제/`)이며 코드와 기록을 함께 둔다 — 한 실험의 자료가 두 곳으로 나뉘지 않게 하기 위해서다. 패키지가 이 폴더들을 import하지 못하게 하는 린트 규칙(Ruff `TID251`)을 처음부터 켜 둔다.

### 30. ADR은 결정마다 파일 하나, 바뀌면 새 ADR로 대체하거나 부분 수정한다
중요한 결정(공개 계약, 데이터 경계, 핵심 기술 선택)만 ADR로 남긴다. 결정이 바뀌면 옛 파일의 본문을 고치지 않고 새 ADR을 쓰며, 옛 파일에는 `Superseded` 표시만 한다. 한 파일에 개정 이력을 누적하는 방식도 검토했으나, 낡은 결정과 현재 결정이 한 파일에서 함께 읽히고 낡은 개정에 "승인됨"이 그대로 남아 에이전트가 오해할 수 있어 택하지 않았다. 대신 `Topic` 항목, 부분 수정 관계(`Amends`), 날짜를 붙인 보충(`Updates`)을 더했다. 평가를 보며 반복하는 조정은 ADR이 아니라 실험 기록에 남긴다. `scripts/validate_docs.py`가 번호 중복, 상태값, 관계의 양방향 일치, 설계 문서의 낡은 ADR 링크를 `make check`에서 검사한다. 규칙: `docs/adr/README.md`.

### 31. 코드 배치표와 import 방향표를 두고, 검사할 수 있는 것은 검사로 강제한다
에이전트는 글로 쓴 금지를 놓치기 쉽고 저장소에 있는 코드를 패턴으로 보고 복사한다. 그래서 (1) 같은 종류의 코드가 놓일 자리를 하나로 정한 배치표와 (2) 누가 누구를 import할 수 있는지 정한 방향표를 `ARCHITECTURE.md`에 두고, (3) 방향표는 Import Linter 계약으로 옮겨 `make check`에서 실패하게 한다. 계약 이름에는 고치는 방법까지 적는다. 계약을 켜는 시점을 사람의 기억에 맡기지 않도록, 모듈 폴더가 둘 이상인데 계약이 없으면 `make check`가 실패한다(`scripts/check_architecture.py`). 계약을 켠 뒤에는 `exhaustive` 옵션 때문에 새 폴더를 층 목록에 적어야 통과한다. 목표 구조의 폴더를 미리 만들어 두지 않는 것도 같은 이유다 — 빈 폴더는 에이전트에게 채우라는 신호가 되므로, 폴더는 필요할 때 만들고 만드는 순간 검사가 강제되게 했다(확장 기준: `ARCHITECTURE.md` 5절). import 검사는 `import` 문만 보므로 복사와 위치 위반은 잡지 못한다 — 이 부분은 배치표와 리뷰의 몫이다. 같은 실수가 두 번 나오면 지침 문장을 늘리기 전에 검사를 추가하고 기존 사례를 정리한다.

## 선택 확장팩: LLM 프롬프트 실험형 프로젝트

프롬프트를 반복 튜닝하며 성능을 추적하는 프로젝트(`/home/wonjun/db_mapping`이 실제 사례)에는 아래 패턴이 강력하지만, 학습 파이프라인·백엔드 서비스 등 다른 성격의 프로젝트엔 안 맞을 수 있어 기본 템플릿에는 넣지 않는다. 필요하면 프로젝트에서 직접 추가한다.

- **실험 로그 3층 구조**:
  - `experiment_log.md` — 무엇을 바꿨고 왜 했는지
  - `scoreboard.md` — 조건별 점수 비교표
  - `experiments/NNN-주제/README.md` — 실패 원인 등 심층 분석
- **`results/active|archive/EXP_NN/{raw,summary}`**: 실험 반복 실행의 원본 결과와 요약을 EXP ID 기준으로 정리. `outputs/`(README용 대표 샘플)와는 다른 목적 — 이쪽은 전체 실행 원본 보관용.

## 새 프로젝트 시작 체크리스트

1. 이 템플릿으로 새 repo 생성 → `make setup && make check` 통과 확인 (이게 기준선)
2. GitHub에서 main 브랜치 보호를 켠다 (PR 필수, CI 통과 필수). 템플릿에서 복사되지 않는 설정이다
3. 패키지 이름 변경: `pyproject.toml`의 `name`, `src/my_project/` 폴더, `ARCHITECTURE.md`와 `pyproject.toml` 주석의 `my_project`
4. `README.md`, `AGENTS.md`의 `{placeholder}` 채우기
5. `.env.example`을 실제 필요한 환경변수로 갱신
6. `docs/requirements.md`, `docs/design.md`의 자리표시를 채운다 (최초 전달 자료가 있으면 `docs/handoff.md`에 원본 그대로 보존)
7. `ARCHITECTURE.md`, `.claude/rules/GOTCHAS.md`, `.claude/LEXICON.md`의 예시를 실제 내용으로 교체 (안 쓸 파일은 삭제)
8. `src/my_project/` 안에 모듈 폴더가 둘 이상 생기면 `make check`가 실패하며 알려 준다 — `pyproject.toml`의 `[tool.importlinter]` 주석을 해제하고 이름을 교체한다
9. `tests/test_data_contract_example.py`를 실제 테스트로 교체
10. `Makefile`의 `run` 타깃 주석 해제 후 실행 명령 정의
11. 중요한 기술 결정이 생기면 `docs/adr/`에 기록하고, 여러 세션에 걸친 작업은 `docs/plans/`에 Plan을 쓴다
12. 상태 배지를 `active`로 유지, 프로젝트 종료 시 `archived`로 변경
13. LLM 프롬프트 실험형 프로젝트라면 위 확장팩 패턴 중 필요한 것만 추가
