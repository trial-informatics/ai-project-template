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
6. CLAUDE.md·AGENTS.md·README.md에 적힌 저장소 안 경로가 실제로 있는지
   ("예시 파일"·"이 템플릿을 처음 사용한다면" 안내가 남은 문서는 건너뛴다)
7. 현재 설계·요구사항 문서의 `Last reviewed` 날짜. 없거나 미래면 오류,
   90일이 지났으면 경고(실패 아님). 자리표시 `{YYYY-MM-DD}`는 아직 안 채운 것으로 보고 건너뛴다

--report: 오류와 경고를 GitHub 이슈 본문(Markdown)으로 출력하고 늘 0으로 끝난다.
문제가 없으면 아무것도 출력하지 않는다(주간 점검 workflow용).
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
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
CODE_PATH_RE = re.compile(r"`([^`\s]+)`")
URL_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
# 경로가 아니라 자리표시·패턴·명령으로 보는 백틱 내용 (`vNNN.json`, `<id>/`, `src/**`, `../x` 등)
NOT_A_PATH_RE = re.compile(r"[<>*{}$=|~:]|NNN|\.\.")
LAST_REVIEWED_RE = re.compile(r"^- Last reviewed:\s*(.*)$")

# 현재 구조를 설명하는 문서. 유효한(Accepted) ADR만 링크해야 한다.
DESIGN_GLOBS = (
    "ARCHITECTURE.md",
    "docs/design.md",
    "docs/designs/**/*.md",
)
# 에이전트 안내 문서. 적힌 경로가 실제로 있어야 한다.
AGENT_DOC_NAMES = ("CLAUDE.md", "AGENTS.md", "README.md")
SKIP_DIRS = {".git", ".venv", "node_modules"}
# 아직 없는 파일·폴더를 조건부로 가리키는 문장. 경로 검사에서 뺀다.
# 필요할 때 만드는 자리(ARCHITECTURE.md 5절)를 문서에서 가리키면 여기에 더한다.
PATH_CHECK_IGNORE = {"docs/adr/index.md", "docs/designs", "docs/runbooks"}
# 아직 채우지 않은 템플릿 문서의 표시. 이 표시가 남은 문서는 경로 검사에서 뺀다.
EXAMPLE_MARKERS = ("**예시 파일**", "이 템플릿을 처음 사용한다면")
# 사람이 내용을 확인하는 현재 문서. 머리말에 `Last reviewed`를 둔다.
# 요구사항·설계를 기능별로 나누면(ARCHITECTURE.md 5절) 이 목록도 같은 변경에서 바꾼다.
REVIEWED_DOCS = (
    "docs/requirements.md",
    "docs/design.md",
)
REVIEW_PLACEHOLDER = "{YYYY-MM-DD}"
REVIEW_MAX_AGE_DAYS = 90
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


def prose_lines(path: Path) -> list[tuple[int, str]]:
    """코드 펜스 밖의 (줄 번호, 줄)."""
    lines: list[tuple[int, str]] = []
    fence = ""  # 열려 있는 펜스 마커 (닫는 펜스는 같은 문자로 같은 길이 이상)
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = FENCE_RE.match(line)
        if fence:
            if m and m[1][0] == fence[0] and len(m[1]) >= len(fence) and line.strip() == m[1]:
                fence = ""
        elif m:
            fence = m[1]
        else:
            lines.append((lineno, line))
    return lines


def markdown_links(path: Path) -> list[str]:
    """코드 펜스·인라인 코드 밖의 Markdown 링크 대상."""
    return [
        t for _, line in prose_lines(path) for t in LINK_RE.findall(INLINE_CODE_RE.sub("", line))
    ]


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


def git_ignored(root: Path, paths: list[Path]) -> set[Path]:
    """paths 중 .gitignore 대상 (git 저장소가 아니거나 git이 없으면 빈 집합)."""
    rels = sorted({p.relative_to(root).as_posix() for p in paths})
    if not rels:
        return set()
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "check-ignore", "--stdin"],
            input="\n".join(rels),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return set()
    return {root / line for line in out.stdout.splitlines() if line}


def find_agent_docs(root: Path) -> list[Path]:
    """CLAUDE.md·AGENTS.md·README.md. 다른 git 작업 트리(worktree 등)와 .gitignore 대상은 뺀다."""
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not (here / d / ".git").exists()
        )
        found += [here / f for f in filenames if f in AGENT_DOC_NAMES]
    ignored = git_ignored(root, found)
    return sorted(p for p in found if p not in ignored)


def check_agent_doc_paths(root: Path, errors: list[str]) -> None:
    """에이전트 안내 문서의 링크와 백틱 경로가 실제로 있는지.

    링크는 문서 위치 기준으로 푼다. 백틱 경로는 문서 폴더, 서비스 폴더(`db_mapping/` 등),
    저장소 루트 중 하나에서 첫 폴더가 실제로 있을 때만 경로로 보고 검사한다
    (`H.1/H.2` 같은 요소 번호를 경로로 오인하지 않기 위해). .gitignore 대상은 통과시킨다.
    """
    root = root.resolve()
    missing: list[tuple[str, str, list[Path]]] = []  # (위치, 적힌 값, 후보 경로들)
    for doc in find_agent_docs(root):
        if any(marker in doc.read_text(encoding="utf-8") for marker in EXAMPLE_MARKERS):
            continue
        rel_doc = doc.relative_to(root)
        anchors = [doc.parent, root / rel_doc.parts[0], root] if len(rel_doc.parts) > 1 else [root]
        for lineno, line in prose_lines(doc):
            where = f"{rel_doc.as_posix()}:{lineno}"
            for target in LINK_RE.findall(INLINE_CODE_RE.sub("", line)):
                rel = target.partition("#")[0]
                if rel and not URL_SCHEME_RE.match(rel):
                    candidates = [(doc.parent / rel).resolve()]
                    if not candidates[0].exists():
                        missing.append((where, target, candidates))
            for token in CODE_PATH_RE.findall(LINK_RE.sub("", line)):
                rel = token.rstrip("/")
                if "/" not in token or token.startswith(("-", "/")) or NOT_A_PATH_RE.search(token):
                    continue
                if rel in PATH_CHECK_IGNORE or not any(
                    (a / rel.split("/")[0]).is_dir() for a in anchors
                ):
                    continue
                candidates = [a / rel for a in anchors]
                if not any(c.exists() for c in candidates):
                    missing.append((where, token, candidates))
    inside = [c for _, _, cs in missing for c in cs if c.is_relative_to(root)]
    ignored = git_ignored(root, inside)
    for where, shown, candidates in missing:
        if not any(c in ignored for c in candidates):
            errors.append(f"{where}: 없는 경로: {shown}")


def check_reviewed_docs(root: Path, today: dt.date, errors: list[str]) -> list[str]:
    """`Last reviewed`가 없거나 형식이 틀리거나 미래면 오류. 기한이 지난 문서는 경고로 돌려준다.

    파일이 없으면 건너뛴다 (옮기거나 지우면 docs/README.md의 링크가 경로 검사에 걸린다).
    """
    warnings: list[str] = []
    for rel in REVIEWED_DOCS:
        path = root / rel
        if not path.exists():
            continue
        value = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                break
            if m := LAST_REVIEWED_RE.match(line):
                value = m[1].strip()
                break
        if value is None:
            errors.append(f"{rel}: 머리말에 `- Last reviewed: YYYY-MM-DD`가 없음")
            continue
        if value == REVIEW_PLACEHOLDER:
            continue
        try:
            reviewed = _iso_date(value)
        except ValueError:
            errors.append(f"{rel}: Last reviewed가 YYYY-MM-DD 형식이 아님: {value}")
            continue
        age = (today - reviewed).days
        if age < 0:
            errors.append(f"{rel}: Last reviewed가 미래 날짜임: {value}")
        elif age > REVIEW_MAX_AGE_DAYS:
            warnings.append(
                f"{rel}: 마지막 확인 {value}, {age}일 지남 (기한 {REVIEW_MAX_AGE_DAYS}일)"
            )
    return warnings


def find_docs(root: Path) -> tuple[list[Path], list[Path]]:
    """검증 대상: (ADR 파일 목록, 설계 문서 목록)."""
    adr_paths = sorted(p for p in (root / "docs" / "adr").glob("*.md") if ADR_FILE_RE.match(p.name))
    design_paths = sorted({p for pattern in DESIGN_GLOBS for p in root.glob(pattern)})
    return adr_paths, design_paths


def validate(root: Path, today: dt.date | None = None) -> list[str]:
    """root 아래 문서를 검증해 오류 메시지 목록을 돌려준다 (비어 있으면 통과)."""
    return run_checks(root, today or dt.date.today())[0]


def run_checks(root: Path, today: dt.date) -> tuple[list[str], list[str]]:
    """(오류, 경고)."""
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
    check_agent_doc_paths(root, errors)
    warnings = check_reviewed_docs(root, today, errors)
    return errors, warnings


def issue_report(errors: list[str], warnings: list[str]) -> str:
    """주간 점검 이슈 본문. 문제가 없으면 빈 문자열."""
    if not errors and not warnings:
        return ""
    parts = [
        "`scripts/validate_docs.py`가 매주 찾은 문서 문제다. "
        "고치면 다음 점검에서 이 이슈가 닫힌다.\n"
    ]
    if warnings:
        parts.append("## 확인 기한이 지난 문서\n")
        parts.append("내용을 읽고 맞으면 머리말의 `Last reviewed`를 오늘 날짜로 바꾼다.\n")
        parts += [f"- {w}" for w in warnings]
        parts.append("")
    if errors:
        parts.append("## 검증 오류\n")
        parts += [f"- {e}" for e in errors]
        parts.append("")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ADR 정적 검증")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--report", action="store_true", help="이슈 본문 출력, 늘 0으로 끝남")
    args = parser.parse_args(argv)
    root: Path = args.root

    errors, warnings = run_checks(root, dt.date.today())
    if args.report:
        print(issue_report(errors, warnings), end="")
        return 0
    for error in errors:
        print(error)
    for warning in warnings:
        print(f"경고: {warning}")
    if errors:
        print(f"문서 검증 실패: 오류 {len(errors)}건")
        return 1
    adr_paths, design_paths = find_docs(root)
    print(f"문서 검증 통과: ADR {len(adr_paths)}개, 설계 문서 {len(design_paths)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
