# AI 프로젝트 템플릿 방향성

이 템플릿이 왜 이런 구조인지, 어떤 전제 위에 서 있는지 기록한다. 구조를 바꾸고 싶다면 먼저 이 문서를 읽고 전제가 여전히 맞는지 확인한다.

**템플릿 버전: 2026.10** (결정 1–31 반영) · 원본: {템플릿 repo URL — 템플릿 유지자가 배포 전에 채운다} · 구조를 바꾸면 이 줄과 결정 번호를 함께 갱신하고, 템플릿 저장소에 같은 이름의 git tag를 단다.

## 전제

- 팀은 **AI 엔지니어팀**이며, 협업(공동 작업)보다는 **각자가 자신의 프로젝트를 단독으로 맡아 처음부터 끝까지 진행/완료**하는 구조다.
- 리뷰어가 상시 붙지 않는다. 품질의 안전장치는 (1) 본인 습관, (2) AI 코딩 에이전트가 따르는 규칙, (3) CI다.
- 결과물은 시각적으로 잘 보여야 한다 — README만 봐도 무엇을 했고 결과가 어땠는지 파악 가능해야 한다.
- 구성원의 OS는 Linux·macOS·Windows 혼합이다 — 템플릿의 명령·스크립트는 세 환경에서 같은 뜻이어야 한다 (결정 25).
- 범위 밖: Docker·배포·서빙 인프라. 필요한 프로젝트에서 추가한다.

## 결정과 이유

### 1. 별도 template repository로 배포
GitHub의 "Use this template" 기능으로 새 프로젝트 생성 시 구조를 그대로 복제한다. 조직 표준 문서 저장소가 아니라 실제로 써먹을 수 있는 스타터로 만든다. 생성 후 템플릿 개정을 받아오는 방법은 결정 30.

### 2. 브랜치 전략: main 직접 커밋
단독 담당 프로젝트에서는 PR 리뷰 오버헤드가 실익이 적다. 대신 [커밋 메시지 컨벤션](conventions/commit_message_convention.md)을 일관되게 지켜(훅으로 강제하지는 않음 — 결정 10) 히스토리를 대체 문서로 쓴다. 담당자가 2명 이상이 되면 GitHub 브랜치 보호(main에 PR 필수 + CI 통과) 하나만 켠다 — `ci.yml`의 `pull_request` 트리거가 이미 있어 파일 변경은 없다. PR 템플릿은 그때도 두지 않는다(커밋 컨벤션이 본문을 대신).

### 3. README 3단 구조
- **메인 README**: 개요 + 상태 배지 + 결과 요약 + 시각화 (한눈에 파악용)
- **`docs/experiments/`**: 상세 실험 기록 (근거 자료)
- **`CLAUDE.md`**: 에이전트 규칙·폴더 역할·완료 기준 (결정 21 이후 진입점·의존성 지도 본체는 `.claude/ARCHITECTURE.md`)

세 층을 분리해서, 사람은 README만 봐도 되고 AI는 CLAUDE.md를 따라가면 되도록 한다.

### 4. 폴더 구조는 공통 톱레벨만 강제
`docs/`, `tests/`, `secrets/`(gitignore), `CLAUDE.md`, `README.md`는 표준화하되, 소스 코드 폴더 이름은 강제하지 않는다 (`src/` 강제는 Python 도메인 패키지 관행과 맞지 않음). 규칙은 하나뿐이다: **소스 코드는 하나의 top-level 패키지 폴더에 모은다.**

### 5. CLAUDE.md 기본 양식 포함
리뷰어가 없는 구조이므로, AI 에이전트가 지키는 규칙(요구사항 명확화·최소 변경 원칙, TDD 기준, secrets 접근 금지)을 프로젝트 시작 시점부터 표준화해 최소 품질 바닥선과 인수인계 가능성을 확보한다. 개인 글로벌 CLAUDE.md(`~/.claude/CLAUDE.md`)와는 계층이 다르며 서로 겹치지 않는다. 고유명사 슬로건 대신 내용을 풀어 쓴다 — 개인 스킬이 없는 구성원·에이전트에게도 같은 뜻이어야 한다.

### 6. 프로젝트 상태는 README 배지로만 관리
별도 대시보드 없이 README 상단 배지(Active/Maintenance/Archived)로 충분하다. 관리 부담을 늘리지 않는다.

### 7. 이슈 템플릿만 포함, PR 템플릿 없음
main 직접 커밋이 기본이라 PR 템플릿은 불필요하다. 이슈 템플릿은 본인이 할 일·버그를 남겨 추적하는 용도로 유지한다.

### 8. 문서 언어: 한국어 기본, 코드/식별자는 영어
팀 내부 소통 속도를 우선한다. 예외: `docs/CLAUDE_MD_DESIGN_GUIDE.md`(영문 일반론, 결정 31).

### 9. 기술스택: Python 3.12+ / uv 고정
AI 엔지니어팀 작업 대부분이 Python이므로 `pyproject.toml`/`uv.lock` 기반으로 통일한다. `.python-version`(3.12)으로 로컬과 CI가 같은 Python을 쓰게 한다 — 없으면 uv가 머신마다 다른 버전(3.12~3.14)을 골라 mypy 판정이 갈릴 수 있다.

### 10. CI는 강제하지 않되 기본 워크플로우로 포함, 커밋 컨벤션도 강제하지 않음
리뷰가 없는 구조라 CI가 유용한 안전장치이긴 하지만, 단독 프로젝트 성격상 강제하지는 않는다. 템플릿에는 lint+test 기본 워크플로우(`.github/workflows/ci.yml`)를 예시로 포함해두고, 필요 없으면 지우거나 바꿔도 된다. 커밋 메시지 형식도 마찬가지로 hook으로 강제하지 않고 문서 안내로만 둔다.

> **개정 (2026-08, 결정 17과 함께)**: 로컬 `make check` 통과는 커밋의 **필수 게이트**로 격상한다.
> CI는 여전히 hook으로 강제하지 않되 "백스톱" 역할로 재정의 — 깨끗한 환경에서의 의존성 검증과,
> 로컬 게이트를 건너뛴 경우의 사후 검출을 담당한다. 커밋 컨벤션은 기존대로 권장에 머문다.
> `make check`도 git hook으로 물리 강제하지 않는다 (강제 계층: CLAUDE.md 지시 + CI 백스톱).
>
> **개정 (2026-10, 결정 26)**: "깨끗한 환경 의존성 검증"이 실제로 동작하도록 CI는 `UV_LOCKED=1`로 lock 불일치를 실패시킨다.

### 11. `docs/experiments/`는 `active/` `archive/`로 이원화
사내 선행 프로젝트(db_mapping)에서 검증된 패턴. "지금 유효한 정제된 분석"과 "지나간 탐색·실패한 접근"을 선명히 나누고, 후자를 지우지 않고 보존해 나중에 "왜 그 방법을 버렸는지" 되짚을 근거로 남긴다.

### 12. README에 "어디부터 읽을까" 섹션, `docs/INDEX.md` 상시 포함
단독 담당 구조에서는 인수인계·재진입(오랜만에 돌아온 본인 포함)이 잦다. README 섹션은 4줄로 두고, 나머지 문서(컨벤션·방법론·결정)는 `docs/INDEX.md`가 색인한다. INDEX는 템플릿 문서를 이미 담은 채 배포되며 프로젝트 문서가 늘면 계속 적는다.

### 13. `outputs/`, `scripts/` 폴더 포함
- `outputs/` — README에 보여줄 대표 결과 샘플 전용 폴더. "시각적으로 잘 보여야 한다"는 목표를 코드 산출물 측면에서 충족한다. 대용량 생성물은 여기 두지 않고 gitignore 처리(결정 29). Hydra 기본 `run.dir`과 이름이 겹치므로 런 산출물은 `runs/`로 보낸다(outputs/README.md).
- `scripts/` — 임포트되는 라이브러리 코드(top-level 패키지)와 실행 진입점(`train.py`, `infer.py` 등)을 분리한다. 실행은 `uv run -m scripts.<이름>` — build-system 없는 가상 프로젝트(결정 18)에서는 `python scripts/x.py`가 패키지를 import하지 못한다.

### 14. `eval`은 소스 패키지 내부, `docs/experiments/`와 별도 개념
평가 데이터셋으로 정량 평가를 수행하는 **코드**(`{도메인명}/eval/`)와, 무엇을 왜 시도했는지 적는 **서술형 기록**(`docs/experiments/`)은 성격이 다르다. 소스 패키지 이름을 강제하지 않으므로(결정 4) `eval/`은 실제 폴더를 스캐폴드하지 않고 `CLAUDE.md`에 컨벤션으로만 명시한다. 호출 표준은 `make eval`(Makefile 주석 스캐폴드, 게이트 밖).

### 15. `prompts/` 폴더를 코어로 격상
LLM 프롬프트를 다루지 않는 프로젝트도 있지만, AI 엔지니어팀 프로젝트 대부분이 프롬프트를 반복 튜닝하므로 `outputs/`, `scripts/`와 동급의 기본 스캐폴드로 포함한다. 파일 네이밍 규칙(순번 등)은 프로젝트마다 다를 수 있어 템플릿 레벨에서 강제하지 않고 `prompts/README.md`에 "하나를 정해 일관되게 쓰라"는 가이드만 남긴다. "기존 파일 수정 금지, 새 순번 추가" 규칙은 에이전트가 어기는 순간을 스스로 모르는 함정이므로 CLAUDE.md 폴더 역할에도 적는다.

### 16. 실험 코드는 제품화 시 그대로 승격하지 않고 재작성
실험 중에는 다양한 시도를 붙였다 뗐다 하며 코드가 지저분해지기 마련이다. 제품화 시점에는 이 실험 코드를 복사·수정해 쓰지 않고, 최소 구현·최고 효율만 남겨 처음부터 재작성한다. Fred Brooks의 "Plan to Throw One Away"(첫 시스템은 파일럿이고 교훈을 바탕으로 다시 설계해야 한다)와, ML 엔지니어링에서 research code와 production code를 별개로 취급하는 통상적 관행과 같은 맥락이다. 이 원칙은 코딩 습관이므로 폴더 구조를 강제하지 않는다 — `CLAUDE.md` 개발 원칙 참고.

### 17. 실행·검증 표준화: Makefile + `make check` 필수 게이트
`make setup / run / test / format / check` 표준 명령을 도입한다. `make check`(포맷→린트→타입→[아키텍처]→테스트)는 코드 수정 후 커밋 전 필수 게이트이며, AI 에이전트의 완료 기준이다(CLAUDE.md에 명시). 완료 조건: **클론 직후 `make setup` → `make check`가 통과해야 한다** (Windows는 Git Bash에서 — 결정 25). 빈 템플릿 상태의 함정은 `tests/conftest.py`가 처리한다 — 테스트 0개(pytest exit 5)를 성공으로 바꾸고, 이 파일이 항상 존재하므로 mypy 대상 `.py`가 0개인 상태도 생기지 않는다. import-linter는 주석 스캐폴드(결정 20). 위험한 변경(대규모 리팩터링, 스키마 마이그레이션)만 브랜치→CI 확인→머지를 쓴다(결정 2의 main 직접 커밋은 유지). 방법론 상세: `docs/CODEBASE_SANITY.md`.

### 18. pytest 채택 (unittest에서 이행) + 빌드 설정 수정
`pytest.raises`·fixture가 데이터 계약 테스트에 잘 맞고, 방법론 문서 예시가 모두 pytest 전제라 이행한다. 같은 작업에서 기존 템플릿의 두 가지 클론 직후 고장을 수정했다: `name = "{project-name}"`은 TOML 파싱부터 실패하므로 유효한 플레이스홀더(`my-project` + TODO 주석)로 교체, hatchling build-system은 패키지 폴더가 없으면 `uv sync`가 깨지므로 제거(virtual project — AI팀 프로젝트는 wheel 빌드가 필요 없고, 필요해지면 그때 추가). 가상 프로젝트에서는 `[project.scripts]` 콘솔 명령이 조용히 무시되므로, CLI 배포가 필요하면 `pyproject.toml` 끝의 `uv_build` 주석 스캐폴드를 해제한다.

### 19. 데이터 계약: pydantic 기본 포함, 원칙은 "경계에서 검증"만 강제
외부 입력(AI 모델 응답, 외부 API, 파일)은 내부 로직에 넘기기 전에 pydantic 모델로 검증한다 — 이 원칙만 CLAUDE.md 컨벤션으로 넣는다. Request/Response/Domain/Persistence 4종 모델 분리는 단일 파이프라인 솔로 프로젝트엔 과할 수 있어 강제하지 않고 `docs/CODEBASE_SANITY.md`에 선택 패턴으로만 서술한다. `tests/test_data_contract_example.py`가 패턴 데모 겸 클론 직후 `make check` 통과를 담보한다(교체 대상 예시 파일). mypy는 pydantic 플러그인(`init_typed = true`)으로 모델 생성자까지 검사한다(결정 28).

### 20. 아키텍처 경계: import-linter 기본 포함 (주석 스캐폴드)
"문서 스코프와 실제 의존성 차단은 별개 문제"이므로 인지적 경계(지도 문서)만으로는 부족하고 기계적 경계가 필요하다. import-linter를 dev 의존성으로 포함하되, 계약은 패키지 이름에 의존하므로(결정 4: 이름 자유) `pyproject.toml`에 주석 스캐폴드로 배포하고 **패키지 안에 계층(domain/·infrastructure/ 같은 서브패키지)이 생긴 시점**에 활성화한다 — 계층이 없는 새 패키지에서 켜면 `Module ... does not exist`로 실패하므로 Day-0 작업이 아니다. 실사용자가 필요 없다고 판단하면 빼면 된다 — 템플릿은 미리 걸러주지 않고 판단 재료를 제공한다.

### 21. 코드 지도: GOTCHAS는 상시 로드, ARCHITECTURE·LEXICON은 포인터
배치 원칙 — **필요한 순간을 AI가 스스로 알 수 없는 것(함정, unknown unknown)은 상시 로드, 스스로 알 수 있는 것(구조·용어 질문, known unknown)은 포인터**. Claude Code의 검증된 메커니즘상 `.claude/rules/`의 frontmatter 없는 파일은 세션 시작 시 자동 로드되므로 GOTCHAS.md만 거기 두고, ARCHITECTURE.md·LEXICON.md는 `.claude/` 직하에 두어 루트 CLAUDE.md의 안내를 보고 필요할 때 읽게 한다. 세 파일 모두 **빈 껍데기가 아니라 예시(팀 실사례 도메인: 임상 PDF→ICH 매핑)로 채워 배포**한다 — 빈 지도는 채워지지 않은 채 방치되고, 예시는 형식을 가르친다. 예시 지도가 교체 전까지 "거짓말하는 지도"가 되지 않도록 지도 2종(ARCHITECTURE·LEXICON) 상단과 CLAUDE.md에 "적힌 경로가 저장소에 없으면 지도로 삼지 말라"는 에이전트 지시를 둔다. 판정 기준은 ARCHITECTURE의 진입점 경로이고 LEXICON은 ARCHITECTURE를 따른다. GOTCHAS의 보편 항목([공통])은 교체 전까지 그대로 적용된다. 방법론 상세: `docs/CODE_CARTOGRAPHY.md`.

### 22. 모듈별 CLAUDE.md는 조건부 (결정 4 유지)
단일 top-level 패키지 기본 구조에서는 루트 CLAUDE.md 하나로 시작한다. 독립 책임·별도 의존성 규칙·반복되는 특수 실수·별도 검증 절차를 가진 서브모듈이 분화되면 그 폴더에 CLAUDE.md를 추가한다. 하위 폴더 CLAUDE.md는 해당 폴더 파일 작업 시 자동 로드되어 루트와 **함께 적용**된다(덮어쓰기가 아님 — 공식 문서로 검증). 작성 양식은 `docs/CODE_CARTOGRAPHY.md` 4절.

### 23. AI Readiness 건강도 검사는 템플릿 범위 외 — 별도 도구(skill)로
외부 강의에서 제안된 루브릭 채점·HTML 대시보드·크론잡·자동 개선 PR은 템플릿에 파일로 넣지 않는다. 프로젝트마다 반복 설치할 성격이 아니라 **한 번 만들어 모든 프로젝트에 적용하는 도구**이므로 Claude Code skill로 구현하는 것이 맞다. 상태: 미착수, 추적 이슈 없음 — 필요해지면 재논의한다. 그때까지 주기 점검은 수동이다(CODE_CARTOGRAPHY 6절).

### 24. 지도 갱신 보장: CLAUDE.md 지시 + Stop 훅 (확인 강제, 갱신 강제 아님)
"이 변경이 아키텍처를 바꿨는가?"는 판단 문제라 훅으로 완전 강제하면 오탐(모든 편집마다 지도 수정 요구) 아니면 누락이 된다. 대신 결정적으로 감지 가능한 신호 — `tests/` 제외 `.py` 파일의 추가·삭제·이동 — 가 있는데 `ARCHITECTURE.md`가 안 바뀐 채 작업을 끝내려 하면 Stop 훅(`.claude/hooks/check-architecture-map.sh`, `.claude/settings.json`에 등록)이 종료를 한 번 막고 갱신 여부를 확인시킨다. 구조 변경이 아니라고 판단하면 에이전트는 그대로 종료할 수 있다(무한 루프는 `stop_hook_active` 가드 + "같은 집합엔 1회" 상태로 이중 방지 — 결정 27). 함수 내부 수정(M)은 감지하지 않는다 — 지도에 안정적인 정보만 적는 원칙(결정 21)과 짝을 이룬다.

### 25. 크로스플랫폼(Windows 포함) 지원: make 유지 + 셸 중립 레시피 + 줄바꿈·Python 버전 고정
팀은 OS 혼합이다. `make`는 문서·CI·완료 기준이 모두 묶여 있어 유지하되, Windows 구성원은 `winget install -e --id ezwinports.make`로 1회 설치하고 Git Bash에서 실행한다(Claude Code의 Bash 도구·훅도 Git Bash로 실행됨). Makefile 레시피는 sh와 cmd.exe에서 뜻이 같은 `uv run …` 명령만 쓴다 — 기존의 `find | grep` mypy 가드와 `|| test $$? -eq 5`는 PowerShell/cmd에서 깨졌고(결정 17의 conftest.py 방식으로 대체), 레시피 안의 탭 들여쓴 주석은 셸로 전달·에코되므로 주석은 열 0에 둔다. `.gitattributes`(`* text=auto eol=lf`)로 줄바꿈을 고정하고, `.python-version`으로 Python을 일치시킨다(결정 9). Windows MAX_PATH(260자) 때문에 긴 경로·OneDrive 폴더에서는 `.venv` 안 컴파일 확장 모듈(mypy 등) 로드가 깨질 수 있어 README에 짧은 경로 안내를 둔다. 대체 러너(poethepoet·just)는 검토했으나 결정 17과 문서 수십 곳을 바꾸는 비용 대비 실익이 작아 채택하지 않았다.

### 26. CI는 lock 불일치를 실패시킨다 (`UV_LOCKED=1`)
`uv sync`/`uv run`은 pyproject.toml과 uv.lock이 어긋나면 조용히 재잠금해 통과하므로 결정 10 개정의 "깨끗한 환경 의존성 검증"이 실제로는 동작하지 않았다. `ci.yml`에 `UV_LOCKED=1`을 두어 불일치 시 실패시키고, 로컬은 자동 재잠금을 유지한다(프로젝트명 변경 후 `uv lock` → uv.lock 함께 커밋). 액션은 Node 24 런타임 버전(`actions/checkout@v7`, `astral-sh/setup-uv@v10.2.0` — setup-uv는 v8부터 메이저 floating 태그가 없어 전체 버전을 쓴다)으로 올리고 `permissions: contents: read`를 명시한다. Python 설치 스텝은 없앤다 — `uv sync`가 `.python-version`대로 설치한다.

### 27. Stop 훅 개정: 감지 누락 보완 + 같은 후보 집합엔 1회만 질문
원 스크립트는 `AM`·`RM`·`MD`(추가/이동 후 재수정), 한글·공백 경로, tests/↔패키지 경계 이동을 놓쳤고, 같은 미커밋 상태에서 매 턴 종료를 막아 라운드트립을 늘렸으며, ARCHITECTURE.md를 삭제한 프로젝트에서는 영구히 갱신을 요구했다. 개정판은 pathspec(`-- '*.py' ':!tests/'`, `core.quotePath=false`)과 XY 정규식 `^([ADRC?]|.[ADRC])`로 감지하고, 후보 집합을 `.git/arch-check-asked`에 기록해 같은 집합엔 한 번만 물으며(후보가 사라지면 초기화), 지도 파일이 없으면 조용히 비활성화되고, 후보가 많으면 20건까지만 출력한다. 작업 트리 기준이라 커밋까지 마친 변경은 보지 못한다 — 커밋 요청 시에는 CLAUDE.md 지시가 담당한다. 같은 파일의 git 상태 코드가 바뀌면(`??` → `A` → `AM`) 한 번 더 물을 수 있다. `settings.json`은 변경 없음(Stop 훅은 matcher를 쓰지 않는다 — 공식 문서).

### 28. 함정의 기계 강제: ruff DTZ·BLE·I002, mypy 플러그인·unused-ignore 검출
"기계가 판단할 수 있는 것은 도구로"(CODEBASE_SANITY 3절)에 따라 GOTCHAS의 naive datetime(`DTZ`)·광역 except(`BLE`)와 `from __future__ import annotations` 컨벤션(isort `required-imports` → `I002`)을 ruff로 강제한다. 포매터가 못 자르는 긴 문자열·주석은 E501 임계를 120자로 둔다(포맷 폭 100 유지). 문서(`.md`) 코드블록은 게이트에서 제외한다 — ruff 0.14+는 md 코드블록도 포맷하므로 실험 노트의 의사코드 때문에 게이트가 깨지는 것을 막는다. mypy는 `warn_unused_ignores`, pydantic 플러그인(`init_typed = true` 필수 — 없으면 오히려 느슨해짐), `explicit_package_bases`(`tests/__init__.py`와 짝 — 동일 파일명 충돌 방지)를 켠다. GOTCHAS의 날짜·예외 항목은 도구가 못 잡는 부분(기존 날짜 유틸 재사용)과 이유를 알려 주려고 남긴다.

### 29. .gitignore 기본값: 데이터·학습 산출물·개인 설정 차단
`data/`·`runs/`·`checkpoints/`·`wandb/`·`mlruns/`·`.ipynb_checkpoints/`를 기본 무시해 임상 데이터(PHI)·대용량 산출물의 실수 커밋을 막는다(소형 비식별 픽스처는 `tests/fixtures/`, README용 샘플은 `outputs/`). `.mypy_cache/`, `CLAUDE.local.md`, `.claude/settings.local.json`(Claude Code는 전역 git excludes에만 자동 추가), OS 잡파일도 포함한다.

### 30. 템플릿 버전 표기와 업데이트 반영 방법
"Use this template"는 1회 복사라 생성된 저장소가 어느 개정본에서 왔는지 알 수 없었다. 이 문서 상단에 템플릿 버전을 적고, 템플릿 저장소에 같은 이름의 git tag를 둔다. 업데이트 반영은 `git remote add template <위 원본 URL> && git fetch template && git diff template/main -- .claude/hooks .claude/settings.json .github Makefile pyproject.toml .gitattributes .python-version .gitignore tests/conftest.py docs/CODEBASE_SANITY.md docs/CODE_CARTOGRAPHY.md`로 차이만 골라 반영한다. `.claude/`의 지도 3종(ARCHITECTURE·LEXICON·rules/GOTCHAS)은 프로젝트 소유라 제외하고, `.gitignore`·`.python-version`·`pyproject.toml`은 프로젝트 값이 섞여 있으니 차이를 골라 반영한다. copier/cruft 같은 템플릿 동기화 도구는 솔로·최소 구조에 비대해 채택하지 않는다.

### 31. 범용 참고 문서는 `docs/`로
`CLAUDE_MD_DESIGN_GUIDE.md`(영문 일반론, 847줄)는 루트에서 `docs/`로 옮긴다 — 루트에는 사람·에이전트가 매번 보는 파일만 둔다. 축약·번역 여부는 출처 확인 후 결정한다. 이 템플릿의 적용 체계(`docs/CODE_CARTOGRAPHY.md`)와 다르면 적용 체계가 우선한다.

## 선택 확장팩: LLM 프롬프트 실험형 프로젝트

프롬프트를 반복 튜닝하며 성능을 추적하는 프로젝트(사내 선행 프로젝트 db_mapping이 실제 사례)에는 아래 패턴이 강력하지만, 학습 파이프라인·백엔드 서비스 등 다른 성격의 프로젝트엔 안 맞을 수 있어 기본 템플릿에는 넣지 않는다. 필요하면 프로젝트에서 직접 추가한다.

- **실험 로그 3층 구조**:
  - `experiment_log.md` — 무엇을 바꿨고 왜 했는지
  - `scoreboard.md` — 조건별 점수 비교표
  - `docs/experiments/active/<파일명 규칙>` — 실패 원인 등 심층 분석 (파일명 규칙은 `docs/experiments/README.md`를 따른다)
- **`results/active|archive/EXP_NN/{raw,summary}`**: 실험 반복 실행의 원본 결과와 요약을 EXP ID 기준으로 정리. `outputs/`(README용 대표 샘플)와는 다른 목적 — 이쪽은 전체 실행 원본 보관용.

## 새 프로젝트 시작 체크리스트

0. (Windows) Git for Windows 설치, `winget install -e --id ezwinports.make`, 동기화 폴더 밖 짧은 경로에 클론, 명령은 Git Bash에서 실행
1. 이 템플릿으로 새 repo 생성 → `make setup` → `make check` 통과 확인 (이게 기준선)
2. 자리표시자 채우기 — `README.md`(상단 안내 블록 삭제 포함), `CLAUDE.md`, `docs/conventions/commit_message_convention.md`(scope 표), `scripts/README.md`. 잔여 확인: `grep -n "{" README.md CLAUDE.md scripts/README.md docs/conventions/commit_message_convention.md .env.example | grep -v "{도메인명}"` (`{도메인명}`은 5단계에서 처리)
3. `.env.example`을 실제 필요한 환경변수로 갱신
4. `pyproject.toml`의 프로젝트명 수정(`my-project` → 실제 이름) → `uv lock` → `uv.lock`과 함께 커밋 (안 하면 CI가 lock 불일치로 실패)
5. 소스 코드 top-level 패키지 폴더 하나 생성(이름 자유) + **같은 작업에서** `.claude/ARCHITECTURE.md`·`LEXICON.md`·`rules/GOTCHAS.md`의 예시를 실제 내용으로 교체 (Stop 훅이 `.py` 추가를 감지하므로 함께 해야 한 번에 통과). 교체한 지도·GOTCHAS 상단의 ⚠️·안내 블록은 삭제한다. 이어서 `grep -rn "{도메인명}" README.md CLAUDE.md scripts/README.md .env.example pyproject.toml`로 남은 자리표시자를 확인한다. 지도 파일을 지우려면 `CLAUDE.md` 코드 지도 포인터도 함께 제거한다 (Stop 훅은 지도가 없으면 자동 비활성이므로 `settings.json` 등록은 그대로 둬도 된다)
6. `tests/test_data_contract_example.py`를 실제 테스트로 교체 (삭제만 해도 `conftest.py`가 테스트 0개를 통과 처리)
7. `Makefile`의 `run` 타깃 주석 해제 후 `uv run -m scripts.<진입점>`으로 정의
8. 프로젝트 유형에 안 맞는 스캐폴드 삭제 — 서비스/CLI/ETL이면 `prompts/`, README 결과 요약 표(→ 사용법 절), `CLAUDE.md`의 평가·실험 관련 줄 (`prompts/`를 지우면 `CLAUDE.md`의 prompts 줄과 "활성 프롬프트 버전" 문구, README 트리 행도 정리)
9. 상태 배지를 `active`로 유지, 프로젝트 종료 시 `archived`로 변경
10. (계층이 분리되는 시점, Day-0 아님) import-linter 활성화: `pyproject.toml` 주석 해제 + `Makefile` `lint-imports` 줄 해제 — 새 패키지에 domain/infrastructure 서브패키지가 없으면 실패한다
11. LLM 프롬프트 실험형 프로젝트라면 위 확장팩 패턴 중 필요한 것만 추가; CLI 배포가 필요하면 `pyproject.toml`의 build-system 주석 해제 후 `uv sync` → 바뀐 `uv.lock`을 함께 커밋
