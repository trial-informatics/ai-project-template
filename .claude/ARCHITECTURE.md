# Architecture Map (아키텍처 지도)

> ⚠️ **예시 파일** — 아래 내용은 작성 형식을 보여주는 예시다 (도메인: 임상 PDF → ICH E2B(R3) 매핑).
> 프로젝트 시작 시 전부 실제 구조로 교체하라. 아직 구조가 없으면 첫 모듈이 생기는 시점에 채워라.
>
> 이 파일은 자동 로드되지 않는다. 루트 `CLAUDE.md`가 "탐색 전에 이 파일을 읽어라"고 안내한다.
> **탐색을 시작하기 전에 이 지도를 먼저 읽으면 관련 없는 파일을 여는 토큰 낭비를 줄일 수 있다.**

## 1. Module Entry Points (진입점)

기능을 추가하거나 버그를 고칠 때 아래 진입점에서 탐색을 시작한다.

| 도메인 | 진입점 | 역할 |
|---|---|---|
| PDF 추출 | `mapping/extract/extractor.py` | PDF → 구조화 데이터 추출의 단일 진입점 |
| ICH 매핑 | `mapping/ich/mapper.py` | 추출 결과 → E2B(R3) element 매핑 |
| 평가 | `mapping/eval/run_eval.py` | 평가 데이터셋 기반 정량 평가 실행 |
| 실행 스크립트 | `scripts/` | 파이프라인 실행 진입점 (패키지 코드와 분리) |

## 2. Dependency Direction (의존성 방향)

```mermaid
flowchart TD
    S[scripts/] --> SV[mapping/services]
    SV --> D[mapping/domain<br/>스키마·비즈니스 규칙]
    SV --> I[mapping/infrastructure<br/>Vertex AI·외부 API]
    I --> D
```

- 허용: `services → domain`, `services → infrastructure`, `infrastructure → domain` (스키마 참조)
- 금지: `domain → infrastructure` (핵심 규칙이 외부 SDK를 몰라야 함), `domain → scripts`
- 이 규칙은 import-linter가 기계적으로 강제한다 (`pyproject.toml`의 `[tool.importlinter]`).

## 3. 수정 금지·주의 구역

- `legacy/` — 하위 호환성 전용. 신규 기능 추가 금지.
- `prompts/` — 프롬프트 스냅샷 이력. 기존 파일을 수정하지 말고 새 순번으로 추가.
- `docs/experiments/archive/` — 보존용 과거 기록. 수정하지 않는다.
