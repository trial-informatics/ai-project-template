# Domain Lexicon (도메인 용어집)

> ⚠️ **예시** (도메인: 임상 PDF → ICH E2B(R3) 매핑) — ARCHITECTURE.md가 예시 상태면 이 파일도 예시 상태다.
> 예시 명칭을 실제 필드명으로 삼지 말고, 첫 용어 혼란이 생길 때 실제 용어로 교체한다.
>
> 이 파일은 자동 로드되지 않는다. 비즈니스 용어와 코드 명칭이 헷갈릴 때 읽는다.

## 용어 매핑

| 비즈니스/기획 용어 | 코드/데이터 명칭 | 설명 및 주의사항 |
|---|---|---|
| 보고 용어 (reported term) | `reported_term` | 보고자가 기술한 원문 그대로의 이상반응 명칭. **MedDRA term과 섞지 않는다** |
| MedDRA 용어 | `meddra_term` | MedDRA 사전에 코딩된 표준 명칭. 보고 용어와 별개 필드 |
| ICH element | `element_id` | E2B(R3) 규격의 element 식별자 (예: `E.i.1.1a`). **임의로 추론해 만들지 않는다** |
| 중대한 이상반응 | `SAE` | Serious Adverse Event. AESI와 다른 개념 |
| 특별관심 이상반응 | `AESI` | Adverse Event of Special Interest. SAE 여부와 독립적 |
| 신뢰도 | `confidence` | 모델 출력의 확신도. 0.0~1.0 float. "high/low" 같은 문자열 금지 |

## 헷갈리기 쉬운 쌍

- `reported_term` vs `meddra_term` — 전자는 원문, 후자는 표준 코딩. 저장·비교 시 반드시 구분.
- SAE vs AESI — 둘 다 될 수도, 하나만 될 수도 있다. 하나로 합쳐 다루지 않는다.
