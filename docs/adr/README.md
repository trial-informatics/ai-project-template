# ADR (Architecture Decision Record) 규칙

ADR은 모든 개발 선택을 적는 일지가 아니다. 미래의 구현을 제한하거나 큰 변경 비용, 운영 위험, 장기적 제약을
만드는 **중요한 기술 선택과 그 이유**를 남긴다. 양식은 [template.md](template.md)에 있다.

## 1. 언제 쓰는가

| 수준 | 결정의 성격 | 기록 위치 |
|---|---|---|
| L1 — Implementation | 쉽게 되돌릴 수 있는 함수·설정·코드 변경 | 코드, 테스트, PR |
| L2 — Design | 모듈 내부 처리 흐름, 상세 알고리즘, 내부 데이터 계약 | `docs/design.md`, 필요시 Plan |
| L3 — Architecture | 장기적 제약, 모듈 경계, 공개 계약, 핵심 기술과 운영 방향 | **ADR** + 관련 설계 문서 |

- **필수**: 공개 계약, 시스템·데이터 경계, 권한과 데이터 격리, 배포 단위, 핵심 영속 데이터 형식, 중대한 비기능
  요구사항에 영향을 주는 선택.
- **권장**: 영향 범위가 넓거나, 되돌리기 비싸거나, 코드만으로 선택 이유를 복원하기 어려운 선택.
- **쓰지 않는다**: 평가 결과를 보며 반복하는 조정(프롬프트 문구, 기준값, chunk size 등). 횟수가 많아도 ADR이
  아니다. 변경과 결과는 `experiments/`나 `evals/` 기록에 누적하고, 구조적 영향이 생길 때만 ADR을 검토한다.

예: 저장소 선택(PostgreSQL 대 별도 Vector DB), 동기 처리 대 큐 기반 비동기, 테넌트별 데이터 격리 방식은 L3다.
임베딩 모델 교체는 전체 인덱스를 다시 만들어야 하면 L3, 아니면 L2다.

## 2. 절차

1. ADR이 필요하면 `Proposed` 상태로 쓴다. 대안에는 가능하면 현상 유지도 넣는다.
2. 실험 결과, 공식 문서, 현재 코드처럼 검증 가능한 근거를 적는다. 검증하지 않은 주장은 가정으로 표시한다.
3. 프로젝트 오너가 승인하면 `Accepted`로 바꾼다. **AI 에이전트는 스스로 승인을 대신하지 않는다.**
4. 승인된 결정에 따라 설계 문서와 Plan을 갱신하고 구현한다. 승인은 구현 완료를 뜻하지 않는다.
5. 거절된 제안은 필요하면 `Rejected` 상태로 이유를 남긴다.

## 3. 파일 형식

- 파일명: `docs/adr/NNNN-short-decision-title.md` (예: `0003-use-async-job-processing.md`)
- 번호는 중복 없이 순서대로 붙이고 재사용하지 않는다. ADR 하나는 결정 하나를 다룬다.
- 머리말의 `Status`, `Date`, `Topic`은 필수다.
  - `Status`: `Proposed` | `Accepted` | `Rejected` | `Superseded`
  - `Topic`: 같은 주제의 결정을 묶는 꼬리표(kebab-case). 새 값을 만들기 전에 기존 ADR의 `Topic`을 확인하고
    같은 주제면 같은 값을 쓴다.
  - 관계 항목(`Supersedes` 등)에는 ADR 번호를 적는다 (예: `0004`).

## 4. 승인된 ADR이 달라질 때

결정 하나에 파일 하나를 유지한다. 승인된 ADR의 본문(Context부터 References까지)은 고치지 않으며, 낡은 결정은
지우지 않고 파일 맨 위의 상태로 표시한다.

| 생긴 일 | 처리 |
|---|---|
| 평가를 보며 반복하는 조정 | ADR이 아니다. 실험·평가 기록에 남긴다 |
| 결정은 그대로이고 새 사실을 알게 됨 | 기존 ADR의 `Updates`에 날짜와 함께 덧붙인다 |
| 결정을 통째로 바꿈 | 새 ADR을 쓰고 `Supersedes`에 옛 ADR을 적는다. 새 ADR이 승인되면 옛 ADR을 `Status: Superseded`로 바꾸고 `Superseded by`를 적는다 |
| 결정의 일부만 바꿈 | 새 ADR을 쓰고 `Amends`에 옛 ADR을 적는다. 옛 ADR은 `Accepted`로 두고 `Amended by`만 추가한다 |
| `Proposed` 상태의 제안을 고침 | 그 파일을 직접 고친다 |

- 통째로 바꾸는 것과 일부만 바꾸는 것의 구분: 옛 결정 중 여전히 유효한 부분이 남으면 `Amends`, 남지 않으면
  `Supersedes`다.
- 승인된 ADR에서 허용되는 수정은 `Status`·`Superseded by`·`Amended by` 줄, `Updates` 추가, 의미가 바뀌지 않는
  오탈자·링크 정정뿐이다.
- 관계는 양쪽 파일에 모두 적는다. 낡은 ADR을 연 사람이나 에이전트가 그 파일 안에서 대체 사실을 볼 수 있어야 한다.
- AI 에이전트가 "ADR을 갱신하라"는 요청을 받으면 위 표에서 해당하는 행을 먼저 판단한다. 판단이 어려우면 본문을
  고치지 말고 확인한다.

예시 (엔진 이름과 날짜는 설명용이다):

| 시점 | 생긴 일 | 결과 |
|---|---|---|
| 3월 | OCR 엔진을 A로 결정 | `0001-ocr-engine.md` 작성 (`Topic: ocr-engine`, Accepted) |
| 4월 | 프롬프트와 기준값을 여러 번 조정 | ADR 없음. 실험 기록에 누적 |
| 5월 | 비용이 예상보다 높음을 확인 | `0001`의 `Updates`에 한 줄 추가 |
| 6월 | 표 처리 문제로 B 엔진으로 교체 | `0004` 작성 (`Supersedes: 0001`). `0001`은 `Superseded`, `Superseded by: 0004` |
| 11월 | 송장 문서만 C 엔진으로 보냄 | `0007` 작성 (`Amends: 0004`). `0004`는 `Accepted` 유지, `Amended by: 0007` |

이 시점에 `ocr-engine` 주제에서 유효한 결정은 `0004`와 `0007`이다.

## 5. 현재 유효한 결정을 찾는 방법

- `ARCHITECTURE.md`와 `docs/design.md`의 해당 항목은 유효한(`Accepted`) ADR만 링크한다. 대체가 일어나면 같은
  변경에서 링크를 새 ADR로 옮긴다.
- 같은 주제의 이력은 `Topic`으로 찾는다.
- ADR이 늘어 찾기 어려워지면 `docs/adr/index.md`에 유효한 ADR을 `Topic`별로 정리한다.

## 6. 자동 검사

`make check`가 `scripts/validate_docs.py`를 실행해 다음을 확인한다.

- 파일명 번호와 제목(`# ADR-NNNN: ...`)의 일치, 번호 중복
- 머리말의 필수 항목과 허용값·형식
- `Status: Superseded`와 `Superseded by`의 일치
- `Supersedes` ↔ `Superseded by`, `Amends` ↔ `Amended by`의 양방향 일치
- `ARCHITECTURE.md`, `docs/design.md`, `docs/designs/`가 대체된 ADR이나 없는 ADR 파일을 링크하지 않는지

본문을 고쳤는지는 검사하지 못한다. 4절의 규칙으로 지킨다.
