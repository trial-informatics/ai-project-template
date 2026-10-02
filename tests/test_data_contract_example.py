"""예시 테스트 — 데이터 계약(경계 검증) 패턴 데모.

⚠️ 템플릿 예시 파일이다. 실제 테스트를 추가하기 시작하면 삭제하거나 교체하라.
외부 입력(AI 모델 응답, 외부 API, 파일 파싱 결과)은 이 패턴처럼
pydantic 모델로 경계에서 검증한 뒤 내부 로직에 넘긴다.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel, Field, ValidationError


class MappingResult(BaseModel):
    """외부 입력(AI 응답 등)을 경계에서 검증하는 예시 모델."""

    element_id: str
    value: str
    confidence: float = Field(ge=0.0, le=1.0)


def test_valid_payload_passes() -> None:
    result = MappingResult(element_id="E.i.1.1a", value="Headache", confidence=0.91)
    assert result.confidence == 0.91


def test_wrong_type_is_rejected() -> None:
    with pytest.raises(ValidationError):
        MappingResult(element_id="E.i.1.1a", value="Headache", confidence="high")  # type: ignore[arg-type]


def test_missing_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        MappingResult(value="Headache", confidence=0.5)  # type: ignore[call-arg]
