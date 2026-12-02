"""ADR 정적 검증 (로컬 전용 — 네트워크·AI 호출 없음).

사용: uv run python scripts/validate_docs.py [root]   (기본: 현재 디렉터리)

대상: <root>/docs/adr/NNNN-title.md (template.md, index.md처럼 번호로 시작하지 않는 파일은 제외)

규칙: 결정 하나에 파일 하나. 결정이 통째로 바뀌면 새 ADR이 옛 ADR을 대체(Supersedes)하고,
일부만 바뀌면 부분 수정(Amends)한다. 관계는 양쪽 파일에 모두 적는다.

검사 항목:
1. 파일명 번호와 제목(`# ADR-NNNN: ...`)의 일치, 번호 중복
2. 머리말(`- Status: ...` 줄)의 필수 항목(Status·Date·Topic)과 허용값·형식
3. Status가 Superseded인 것과 `Superseded by`가 있는 것의 일치
4. Supersedes ↔ Superseded by, Amends ↔ Amended by의 양방향 일치
5. 설계 문서가 대체된(Superseded) ADR이나 없는 ADR 파일을 링크하지 않는지
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, Field, ValidationError

ADR_FILE_RE = re.compile(r"^\d{4}-.+\.md$")
TITLE_RE = re.compile(r"^# ADR-(\d{4}):\s*\S")
FIELD_RE = re.compile(r"^- ([A-Za-z][A-Za-z ]*?):\s*(.*)$")
NUMBER_RE = re.compile(r"(?<!\d)\d{4}(?!\d)")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")

# 현재 구조를 설명하는 문서. 유효한(Accepted) ADR만 링크해야 한다.
DESIGN_GLOBS = (
    "ARCHITECTURE.md",
    "docs/design.md",
    "docs/designs/**/*.md",
)
# (새 ADR 쪽 항목, 옛 ADR 쪽 항목)
RELATIONS = (("Supersedes", "Superseded by"), ("Amends", "Amended by"))
# 승인을 거친 상태. 이 상태의 ADR이 가리키는 관계는 상대 파일에도 적혀 있어야 한다.
DECIDED = ("Accepted", "Superseded")


def _iso_date(value: object) -> dt.date:
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return dt.date.fromisoformat(value)
    raise ValueError("YYYY-MM-DD 형식이어야 함")


class AdrMeta(BaseModel):
    status: Literal["Proposed", "Accepted", "Rejected", "Superseded"]
    date: Annotated[dt.date, BeforeValidator(_iso_date)]
    topic: Annotated[str, Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]


@dataclass(frozen=True)
class Adr:
    path: Path
    number: str
    meta: AdrMeta | None  # 머리말 검증에 실패하면 None
    relations: dict[str, frozenset[str]]  # 관계 항목 이름 → ADR 번호들


def read_adr(path: Path, errors: list[str]) -> Adr:
    name = path.as_posix()
    number = path.name[:4]
    lines = path.read_text(encoding="utf-8").splitlines()

    title = TITLE_RE.match(next((line for line in lines if line.startswith("# ")), ""))
    if not title:
        errors.append(f"{name}: 첫 제목이 `# ADR-{number}: 제목` 형식이 아님")
    elif title[1] != number:
        errors.append(f"{name}: 제목의 번호(ADR-{title[1]})가 파일명의 번호({number})와 다름")

    # 머리말: 첫 `## ` 제목 전까지의 `- 항목: 값` 줄
    fields: dict[str, str] = {}
    for line in lines:
        if line.startswith("## "):
            break
        if m := FIELD_RE.match(line):
            fields.setdefault(m[1].lower(), m[2].strip())

    meta = None
    try:
        meta = AdrMeta.model_validate(fields)
    except ValidationError as e:
        for err in e.errors():
            errors.append(f"{name}: {'.'.join(str(p) for p in err['loc'])}: {err['msg']}")

    relations = {
        key: frozenset(NUMBER_RE.findall(fields.get(key.lower(), "")))
        for pair in RELATIONS
        for key in pair
    }
    return Adr(path, number, meta, relations)


def check_relations(adrs: dict[str, Adr], errors: list[str]) -> None:
    for adr in adrs.values():
        name = adr.path.as_posix()
        for key, numbers in adr.relations.items():
            for n in sorted(numbers):
                if n == adr.number:
                    errors.append(f"{name}: `{key}`가 자기 자신(ADR-{n})을 가리킴")
                elif n not in adrs:
                    errors.append(f"{name}: `{key}`의 ADR-{n}이 없음")

        superseded_by = adr.relations["Superseded by"]
        if adr.meta and (adr.meta.status == "Superseded") != bool(superseded_by):
            errors.append(
                f"{name}: Status가 Superseded인 것과 `Superseded by`가 있는 것은 함께여야 함 "
                f"(현재 Status: {adr.meta.status})"
            )

        for new_key, old_key in RELATIONS:
            # 이 ADR이 새 쪽: 승인된 뒤에는 옛 ADR에도 적혀 있어야 한다
            if adr.meta and adr.meta.status in DECIDED:
                for n in sorted(adr.relations[new_key]):
                    old = adrs.get(n)
                    if old and old is not adr and adr.number not in old.relations[old_key]:
                        errors.append(
                            f"{old.path.as_posix()}: `{old_key}`에 ADR-{adr.number}가 없음 "
                            f"(ADR-{adr.number}의 `{new_key}`와 불일치)"
                        )
            # 이 ADR이 옛 쪽: 가리키는 새 ADR이 이 ADR을 가리키고, 승인된 상태여야 한다
            for n in sorted(adr.relations[old_key]):
                new = adrs.get(n)
                if not new or new is adr:
                    continue
                if adr.number not in new.relations[new_key]:
                    errors.append(
                        f"{new.path.as_posix()}: `{new_key}`에 ADR-{adr.number}가 없음 "
                        f"(ADR-{adr.number}의 `{old_key}`와 불일치)"
                    )
                elif new.meta and new.meta.status not in DECIDED:
                    errors.append(
                        f"{name}: `{old_key}`의 ADR-{n}이 아직 승인되지 않음 "
                        f"(Status: {new.meta.status})"
                    )


def markdown_links(path: Path) -> list[str]:
    """코드 펜스·인라인 코드 밖의 Markdown 링크 대상."""
    targets: list[str] = []
    fence = ""  # 열려 있는 펜스 마커 (닫는 펜스는 같은 문자로 같은 길이 이상)
    for line in path.read_text(encoding="utf-8").splitlines():
        m = FENCE_RE.match(line)
        if fence:
            if m and m[1][0] == fence[0] and len(m[1]) >= len(fence) and line.strip() == m[1]:
                fence = ""
        elif m:
            fence = m[1]
        else:
            targets += LINK_RE.findall(INLINE_CODE_RE.sub("", line))
    return targets


def check_design_links(path: Path, adrs: dict[str, Adr], adr_dir: Path, errors: list[str]) -> None:
    by_path = {adr.path.resolve(): adr for adr in adrs.values()}
    for target in markdown_links(path):
        rel = target.partition("#")[0]
        dest = (path.parent / rel).resolve()
        if not rel or dest.parent != adr_dir.resolve() or not ADR_FILE_RE.match(dest.name):
            continue
        adr = by_path.get(dest)
        if adr is None:
            errors.append(f"{path.as_posix()}: 없는 ADR 파일을 링크함: {target}")
        elif adr.meta and adr.meta.status == "Superseded":
            successors = ", ".join(f"ADR-{n}" for n in sorted(adr.relations["Superseded by"]))
            errors.append(
                f"{path.as_posix()}: 대체된 ADR-{adr.number}을 링크함: {target} "
                f"(링크를 {successors}로 옮겨라)"
            )


def find_docs(root: Path) -> tuple[list[Path], list[Path]]:
    """검증 대상: (ADR 파일 목록, 설계 문서 목록)."""
    adr_paths = sorted(p for p in (root / "docs" / "adr").glob("*.md") if ADR_FILE_RE.match(p.name))
    design_paths = sorted({p for pattern in DESIGN_GLOBS for p in root.glob(pattern)})
    return adr_paths, design_paths


def validate(root: Path) -> list[str]:
    """root 아래 ADR과 설계 문서를 검증해 오류 메시지 목록을 돌려준다 (비어 있으면 통과)."""
    adr_paths, design_paths = find_docs(root)
    errors: list[str] = []
    adrs: dict[str, Adr] = {}  # 번호 → ADR
    for path in adr_paths:
        adr = read_adr(path, errors)
        if adr.number in adrs:
            errors.append(
                f"{path.as_posix()}: ADR 번호({adr.number}) 중복 — "
                f"{adrs[adr.number].path.as_posix()}"
            )
            continue
        adrs[adr.number] = adr
    check_relations(adrs, errors)
    for path in design_paths:
        check_design_links(path, adrs, root / "docs" / "adr", errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ADR 정적 검증")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    root: Path = parser.parse_args(argv).root

    errors = validate(root)
    for error in errors:
        print(error)
    if errors:
        print(f"문서 검증 실패: 오류 {len(errors)}건")
        return 1
    adr_paths, design_paths = find_docs(root)
    print(f"문서 검증 통과: ADR {len(adr_paths)}개, 설계 문서 {len(design_paths)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
