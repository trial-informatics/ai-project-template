# Code Cartography — 에이전트용 코드 지도 만들기

사람을 위한 `README.md`가 "설치·실행 방법"을 설명한다면, 카토그래피는 **에이전트가 단 몇 번의
파일 조회로 목적지에 도달하게 만드는 좌표 지도**다. 지도가 없으면 에이전트는 `payment`가 들어간
파일 30개를 무작정 열어보고, 레거시 파일을 진짜 코드로 오인해 수정한다. 지도가 있으면 진입점으로
바로 이동해 파일 2개만 열고 끝낸다.

> **전제: 지형이 먼저다.** [CODEBASE_SANITY.md](CODEBASE_SANITY.md)의 지형 정비 없이 지도부터
> 그리면 죽은 코드와 나쁜 패턴 위에 좌표를 찍는 것 — 에이전트에게 거짓말을 가르치게 된다.

## 1. 지도 파일 구조

```
프로젝트/
├── AGENTS.md                    [최상위 나침반] 명령·공통 규칙·지도 목차 (도구 공통)
├── CLAUDE.md                    `@AGENTS.md`로 위 파일을 불러온다 (매 세션 자동 로드)
├── ARCHITECTURE.md              [지형도] 진입점·코드 배치표·import 방향표. 필요할 때 읽음
├── .claude/
│   ├── rules/
│   │   └── GOTCHAS.md           [전역 함정] 매 세션 자동 로드
│   └── LEXICON.md               [용어집] 비즈니스 용어 ↔ 코드 명칭. 필요할 때 읽음
└── src/my_project/
    └── {모듈}/
        └── CLAUDE.md            [모듈 현장 매뉴얼] 해당 모듈 작업 시 자동 로드 (조건부 — 아래 4절)
```

## 2. 로딩 정책 — 왜 파일마다 다른가

Claude Code의 실제 로딩 메커니즘 (공식 문서 기준, v2.1.198+):

| 위치 | 로딩 |
|---|---|
| 루트 `CLAUDE.md` (`@AGENTS.md`로 공통 지침을 불러옴) | 세션 시작 시 항상 |
| `.claude/rules/*.md` (frontmatter 없음) | 세션 시작 시 항상 |
| `.claude/rules/*.md` (`paths:` frontmatter 있음) | 매칭 파일을 만질 때 |
| 하위 폴더 `CLAUDE.md` | 그 폴더의 파일을 읽거나 수정할 때 |
| 그 외 (`ARCHITECTURE.md`, `.claude/LEXICON.md` 등) | 자동 로드 안 됨 — 지시를 보고 직접 읽음 |

배치 원칙은 하나다:

> **필요한 순간을 AI가 스스로 알 수 없는 것은 상시 로드, 스스로 알 수 있는 것은 포인터.**

- **GOTCHAS는 상시 로드** — 함정은 밟는 순간을 모른다. `datetime.now()`를 쓰면서 "이게 금지인가?"
  하고 의심할 이유가 없으므로, 찾아보지도 않는다 (unknown unknown). 그래서 `rules/`에 둔다.
- **ARCHITECTURE·LEXICON은 포인터** — "결제 로직이 어디 있지?"는 AI가 모른다는 걸 스스로 아는
  질문이다 (known unknown). `AGENTS.md`의 안내를 보고 필요할 때 읽으면 되고, 탐색이 필요
  없는 요청에서는 토큰을 아낀다.

이 때문에 GOTCHAS는 항상 짧아야 한다 — 전 모듈 공통이면서 어기기 쉬운 것만. 길어지면 상시
로드의 비용이 이득을 넘는다.

## 3. 각 지도 파일 작성법

예시 전문은 실제 파일에 있다: [GOTCHAS](../.claude/rules/GOTCHAS.md) ·
[ARCHITECTURE](../ARCHITECTURE.md) · [LEXICON](../.claude/LEXICON.md)
(임상 PDF → ICH 매핑 도메인 예시로 채워져 배포 — 프로젝트 시작 시 교체).

- **ARCHITECTURE.md** — 진입점 표, 코드 배치표(어떤 코드를 어디에 두는가), import 방향표, 수정 금지 구역.
  다음 질문에 답해야 한다: 어떤 모듈이 존재하는가? 어디서 탐색을 시작하는가? 어떻게 연결되는가?
  어디는 건드리면 안 되는가?
- **LEXICON.md** — 기획 용어 ↔ 코드/DB 명칭 표. "포인트"가 코드에서 `Mileage`인 것처럼 명칭
  불일치가 생길 때마다 한 줄씩 추가한다.
- **GOTCHAS.md** — 전 모듈 공통 함정만. 모듈 전용 함정은 그 모듈의 `CLAUDE.md`로, 도메인 용어
  주의사항은 LEXICON으로 보낸다.

### 안정적인 정보만 기록한다

- 좋음: "카드 검증은 `CardValidator`에서 처리한다", "PG SDK는 `adapters/`에서만 사용한다"
- 나쁨: "`CardValidator`는 현재 83줄이다", "42번째 줄에서 정규식을 사용한다" — 코드 변경과 함께
  즉시 낡아 지도가 거짓말을 하게 된다. **거짓말하는 지도는 지도 없는 것보다 나쁘다.**

## 4. 모듈별 CLAUDE.md — 모듈이 분화되면

이 템플릿은 `src/` 아래 단일 패키지가 기본이므로 처음에는 루트의 `AGENTS.md` 하나로 충분하다.
다음 조건의 서브모듈이 생기면 그 폴더에 `CLAUDE.md`를 추가한다:

- 독립된 책임을 가짐 / 별도 의존성 규칙이 있음 / 특수한 실수가 반복됨 / 별도 검증 절차가 필요함

`validators/`, `utils/` 같은 모든 하위 폴더마다 만들지 않는다. 모듈 문서는 전체 아키텍처를 다시
설명하는 게 아니라 **그 안에서 작업할 때 필요한 것만** 담는 현장 매뉴얼이다:

```markdown
# Extract Module

## Responsibility
담당: PDF → 구조화 데이터 추출, 추출 스키마 검증
담당하지 않음: ICH element 매핑(→ ich/), 평가 실행(→ evals/)

## Entry Points (변경 유형별 시작 파일)
| 변경 작업 | 먼저 볼 파일 | 관련 테스트 |
|---|---|---|
| 추출 로직 | `extractor.py` | `tests/test_extractor.py` |
| 추출 스키마 | `schemas.py` | `tests/test_schemas.py` |

## Dependency Rules
허용: `extract → shared` / 금지: `extract → infrastructure`, `ich`의 내부 모듈 직접 import

## Invariants
- 추출 결과는 저장 전 반드시 스키마 검증을 통과한다.
- 원문(reported term)을 임의로 정규화하지 않는다.

## Local Gotchas
- 스캔 PDF는 텍스트 레이어가 없을 수 있다 — OCR 폴백 경로를 확인하라.

## Validation
make check   # 전체. 모듈만: uv run pytest tests/test_extractor.py
```

루트와 모듈 문서는 함께 적용된다 (모듈이 루트를 덮어쓰는 게 아님) — 서로 충돌하지 않게 유지하라.

## 5. 서브에이전트 스코핑 (선택)

모듈 단위 작업을 서브에이전트에 위임하면 탐색·수정 범위를 더 좁힐 수 있다:

```markdown
---
name: extract-developer
description: 추출 모듈의 기능 구현과 버그 수정
tools: Read, Edit, Write, Bash, Grep, Glob
---
`src/my_project/extract/` 범위에서 작업한다.
작업 전 AGENTS.md, 모듈 CLAUDE.md, ARCHITECTURE.md를 확인한다.
모듈 외부 수정이 필요하면 직접 변경하지 말고 영향 파일과 이유를 먼저 보고한다.
변경 후 make check를 실행한다.
```

## 6. 운용 — 지도를 낡지 않게

```
[1단계: 최소 지도]  →  [2단계: 사고 날 때마다 갱신]  →  [3단계: 주기 점검]
```

1. **최초 작성** — 가장 중요한 도메인 2~3개의 진입점만 ARCHITECTURE.md에 적으면 시작으로 충분하다
   (시작 시점엔 모듈이 그 정도뿐이라서다 — 10개 중 3개만 고르라는 뜻이 아니다).
   성장 규칙: **넓이는 다, 깊이는 최소.** 모듈이 늘면 줄도 늘린다 — 진입점 표 한 줄(~20토큰)은
   엉뚱한 파일 하나를 여는 비용(~3,000토큰)보다 훨씬 싸고, 진입점은 거의 안 낡는다. 반대로 깊이
   (파일 내부 상세, 현재 동작)는 코드 수정마다 낡으므로 지도에 넣지 않는다. 판별: "어디로
   가야/가면 안 되나" → 지도, "그 안에서 어떻게 고치나" → 모듈 CLAUDE.md, "지금 어떻게 구현돼
   있나" → 아무 데도 (코드가 진실).
2. **실시간 갱신** — 에이전트가 엉뚱한 파일을 건드리거나 같은 실수를 반복하면, 먼저 검사(린트 규칙,
   import 계약, 테스트)로 막을 수 있는지 본다. 검사를 추가하고 기존 사례를 정리한 뒤, 검사로 옮길 수 없는
   판단 기준만 GOTCHAS.md(또는 모듈 CLAUDE.md)에 적는다. 글로 쓴 규칙은 가장 약한 방어선이다.
3. **주기 점검** — 지도가 구버전이 되면 거짓말을 한다. 깨진 경로와 오래 확인하지 않은 문서는
   `make check`(`scripts/validate_docs.py`)와 매주 도는 `docs-review-reminder.yml`이 잡는다. 경로는 맞는데
   내용이 틀린 것은 못 잡는다 — 주간 알림을 보고 `/docs-check`(문서와 코드 대조), `/structure-check`
   (안 쓰는·커지는 코드), `/decision-check`(결정과 어긋나는 옛 글)로 확인한다 ([TEMPLATE_GUIDE](TEMPLATE_GUIDE.md) 결정 32, 33 참고).

### 갱신 보장 장치 — 3층

"구조가 바뀌었는가?"는 판단 문제라 훅만으로 완전 강제할 수 없다. 그래서 세 층을 함께 쓴다:

| 층 | 장치 | 역할 |
|---|---|---|
| 지시 | `AGENTS.md` "구조와 결정" 섹션 | 구조를 바꾼 에이전트가 같은 작업 안에서 지도를 갱신 |
| 확인 강제 | Stop 훅 (`.claude/hooks/check-architecture-map.sh`) | 소스 `.py` 추가·삭제·이동이 있는데 ARCHITECTURE.md가 안 바뀐 채 작업을 끝내려 하면, 종료 전에 한 번 갱신 여부를 확인시킨다 (판단은 에이전트가 — 구조 변경이 아니면 그대로 종료 가능) |
| 드리프트 검출 | `make check`의 경로 검사 + 주간 점검 workflow (`docs-review-reminder.yml`), 주간 알림 훅(`.claude/hooks/weekly_check.py`)이 권하는 `docs-check`·`decision-check`·`structure-check` skill | 위 두 층이 놓친 지도-코드 불일치를 잡는 백스톱. 경로 검사는 없는 파일만, skill은 내용 불일치까지 |

훅의 감지 규칙: `tests/` 제외 `.py` 파일의 추가/삭제/이동(git 기준)만 후보로 본다. 함수 내부
수정(M)은 감지하지 않는다 — 지도에는 안정적인 정보만 있으므로 대부분의 수정은 지도와 무관하다.
커밋되지 않은 신규 파일이 남아 있는 동안은 매 작업 종료마다 다시 물을 수 있다 — `make check`
통과 후 바로 커밋하는 기본 흐름을 따르면 발생하지 않는다.

의사결정 기록(ADR)은 `docs/adr/`에 남긴다. 규칙은 [adr/README.md](adr/README.md)에 있다.
