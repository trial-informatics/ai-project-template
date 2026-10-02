# Architecture Map (아키텍처 지도)

> ⚠️ **예시** (도메인: 임상 PDF → ICH E2B(R3) 매핑) — 1·2절의 진입점·모듈 경로가 하나도 저장소에 없으면 이 파일은 아직 예시 상태다.
> 예시 상태의 지도는 지도로 삼지 마라 (적힌 경로를 열거나 이 구조대로 새 모듈을 만들지 말 것). 모듈을 새로 만드는 작업 안에서 실제 구조로 교체한다.
> 1절의 `scripts/` 행과 3절의 `prompts/`·`docs/experiments/archive/` 행은 템플릿 공통 규칙이므로 유지하고, `legacy/` 행은 해당 폴더가 있을 때만 둔다.
>
> 이 파일은 자동 로드되지 않는다 — 루트 `CLAUDE.md`가 탐색 전에 읽으라고 안내한다 (배치 원칙: `docs/CODE_CARTOGRAPHY.md` 2절).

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
- 계층 분리 후 `pyproject.toml`의 `[tool.importlinter]`를 활성화하면 이 규칙을 import-linter가 기계적으로 강제한다 (템플릿 초기 상태는 주석).

## 3. 수정 금지·주의 구역

- `legacy/` — 하위 호환성 전용. 신규 기능 추가 금지.
- `prompts/` — 프롬프트 스냅샷 이력. 기존 파일을 수정하지 말고 새 순번으로 추가.
- `docs/experiments/archive/` — 보존용 과거 기록. 수정하지 않는다.
