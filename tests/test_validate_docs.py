"""scripts/validate_docs.py 테스트 — ADR 대체·부분 수정 규칙의 정적 검증."""

from __future__ import annotations

import datetime as dt
import shutil
import subprocess
from pathlib import Path

import pytest

from scripts.validate_docs import issue_report, main, run_checks, validate

# 0001은 0004로 대체됐고, 0004는 0007로 부분 수정됐다. 유효한 결정은 0004와 0007.
ADR_0001 = """\
# ADR-0001: OCR 엔진 선택
- Status: Superseded
- Date: 2026-03-01
- Topic: ocr-engine
- Owner: 담당자
- Approved by: 담당자
- Supersedes: [이 ADR이 통째로 대체하는 ADR, 해당 시]
- Superseded by: 0004

## Context
PDF에서 필드를 추출해야 한다.

## Decision
A 엔진을 쓴다.

## Updates
- 2026-05-10: 월 비용이 예상의 약 2배로 확인됨. 결정은 유지
"""

ADR_0004 = """\
# ADR-0004: OCR 엔진 교체
- Status: Accepted
- Date: 2026-06-01
- Topic: ocr-engine
- Supersedes: 0001
- Amended by: 0007

## Decision
B 엔진으로 교체한다.
"""

ADR_0007 = """\
# ADR-0007: 송장 문서 라우팅
- Status: Accepted
- Date: 2026-11-18
- Topic: ocr-engine
- Amends: [ADR-0004](0004-replace-ocr-engine.md)

## Decision
송장 문서만 C 엔진으로 보낸다.
"""

DESIGN = """\
# Design
- Last reviewed: {YYYY-MM-DD}

## OCR
- 결정 근거: [ADR-0004](adr/0004-replace-ocr-engine.md), [ADR-0007](adr/0007-route-invoices.md)
"""

A1 = "docs/adr/0001-ocr-engine.md"
A4 = "docs/adr/0004-replace-ocr-engine.md"
A7 = "docs/adr/0007-route-invoices.md"
D = "docs/design.md"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """유효한 ADR 3개와 설계 문서 1개가 있는 저장소 루트."""
    (tmp_path / "docs" / "adr").mkdir(parents=True)
    for rel, text in ((A1, ADR_0001), (A4, ADR_0004), (A7, ADR_0007), (D, DESIGN)):
        (tmp_path / rel).write_text(text, encoding="utf-8")
    return tmp_path


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"테스트 픽스처에 없는 문자열: {old!r}"
    path.write_text(text.replace(old, new), encoding="utf-8")


def assert_error(errors: list[str], fragment: str) -> None:
    assert any(fragment in e for e in errors), f"{fragment!r} 오류가 없음: {errors}"


# --- 통과해야 하는 경우 ---


def test_valid_docs_pass(root: Path) -> None:
    assert validate(root) == []


def test_no_docs_is_valid(tmp_path: Path) -> None:
    """빈 템플릿 상태(ADR·설계 문서 없음)에서도 통과해야 한다."""
    assert validate(tmp_path) == []


def test_unnumbered_files_in_adr_dir_are_ignored(root: Path) -> None:
    for name in ("template.md", "index.md"):
        (root / "docs" / "adr" / name).write_text("# ADR-NNNN: [결정 제목]\n", encoding="utf-8")
    assert validate(root) == []


def test_proposed_replacement_leaves_old_adr_untouched(root: Path) -> None:
    """새 ADR이 승인되기 전에는 옛 ADR을 Superseded로 바꾸지 않는다."""
    proposed = ADR_0007.replace("0007", "0009").replace("Accepted", "Proposed")
    proposed = proposed.replace(
        "- Amends: [ADR-0004](0004-replace-ocr-engine.md)", "- Supersedes: 0004"
    )
    (root / "docs" / "adr" / "0009-new-engine.md").write_text(proposed, encoding="utf-8")
    assert validate(root) == []


def test_examples_in_code_are_not_links(root: Path) -> None:
    example = "\n````markdown\n```text\n[x](adr/0001-ocr-engine.md)\n```\n````\n"
    with (root / D).open("a", encoding="utf-8") as f:
        f.write(example + "인라인 `[y](adr/0001-ocr-engine.md)` 도 무시\n")
    assert validate(root) == []


# --- 번호·머리말 ---


def test_duplicate_number_fails(root: Path) -> None:
    shutil.copy(root / A4, root / "docs" / "adr" / "0004-copy.md")
    assert_error(validate(root), "ADR 번호(0004) 중복")


def test_title_number_must_match_filename(root: Path) -> None:
    edit(root / A7, "# ADR-0007:", "# ADR-0008:")
    assert_error(validate(root), "제목의 번호(ADR-0008)가 파일명의 번호(0007)와 다름")


def test_title_format_is_required(root: Path) -> None:
    edit(root / A7, "# ADR-0007: 송장 문서 라우팅", "# 송장 문서 라우팅")
    assert_error(validate(root), "첫 제목이 `# ADR-0007: 제목` 형식이 아님")


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("- Status: Accepted", "- Status: Approved", "status"),
        ("- Status: Accepted\n", "", "status: Field required"),
        ("- Date: 2026-11-18", "- Date: 2026/11/18", "date: Value error, YYYY-MM-DD"),
        ("- Date: 2026-11-18", "- Date: 2026-11-31", "date"),
        ("- Topic: ocr-engine", "- Topic: OCR Engine", "topic"),
        ("- Topic: ocr-engine\n", "", "topic: Field required"),
    ],
)
def test_invalid_header_fails(root: Path, old: str, new: str, expected: str) -> None:
    edit(root / A7, old, new)
    assert_error(validate(root), f"{A7.rsplit('/', 1)[1]}: {expected}")


# --- 대체·부분 수정 관계 ---


def test_superseded_status_requires_superseded_by(root: Path) -> None:
    edit(root / A1, "- Superseded by: 0004", "- Superseded by: [이 ADR을 대체한 ADR, 해당 시]")
    assert_error(
        validate(root), "Status가 Superseded인 것과 `Superseded by`가 있는 것은 함께여야 함"
    )


def test_superseded_by_requires_superseded_status(root: Path) -> None:
    edit(root / A1, "- Status: Superseded", "- Status: Accepted")
    assert_error(
        validate(root), "Status가 Superseded인 것과 `Superseded by`가 있는 것은 함께여야 함"
    )


def test_accepted_replacement_must_be_recorded_on_old_adr(root: Path) -> None:
    """새 ADR만 쓰고 옛 ADR의 표시를 빠뜨린 경우."""
    edit(root / A1, "- Status: Superseded", "- Status: Accepted")
    edit(root / A1, "- Superseded by: 0004\n", "")
    assert_error(validate(root), "0001-ocr-engine.md: `Superseded by`에 ADR-0004가 없음")


def test_superseded_by_must_be_recorded_on_new_adr(root: Path) -> None:
    edit(root / A4, "- Supersedes: 0001\n", "")
    assert_error(validate(root), "0004-replace-ocr-engine.md: `Supersedes`에 ADR-0001가 없음")


def test_amends_must_be_recorded_on_both_sides(root: Path) -> None:
    edit(root / A4, "- Amended by: 0007\n", "")
    assert_error(validate(root), "0004-replace-ocr-engine.md: `Amended by`에 ADR-0007가 없음")


def test_amended_by_must_be_recorded_on_new_adr(root: Path) -> None:
    edit(root / A7, "- Amends: [ADR-0004](0004-replace-ocr-engine.md)\n", "")
    assert_error(validate(root), "0007-route-invoices.md: `Amends`에 ADR-0004가 없음")


def test_old_adr_cannot_point_to_unapproved_adr(root: Path) -> None:
    edit(root / A4, "- Status: Accepted", "- Status: Proposed")
    assert_error(validate(root), "`Superseded by`의 ADR-0004이 아직 승인되지 않음")


def test_relation_to_missing_adr_fails(root: Path) -> None:
    edit(root / A4, "- Supersedes: 0001", "- Supersedes: 0001, 0002")
    assert_error(validate(root), "`Supersedes`의 ADR-0002이 없음")


def test_relation_to_self_fails(root: Path) -> None:
    edit(root / A4, "- Supersedes: 0001", "- Supersedes: 0001, 0004")
    assert_error(validate(root), "`Supersedes`가 자기 자신(ADR-0004)을 가리킴")


# --- 설계 문서의 링크 ---


@pytest.mark.parametrize(
    ("design", "prefix"),
    [
        ("docs/design.md", "adr/"),
        ("docs/designs/ocr.md", "../adr/"),
        ("ARCHITECTURE.md", "docs/adr/"),
    ],
)
def test_design_must_not_link_superseded_adr(root: Path, design: str, prefix: str) -> None:
    path = root / design
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"[ADR-0001]({prefix}0001-ocr-engine.md#decision)\n", encoding="utf-8")
    assert_error(validate(root), f"{design}: 대체된 ADR-0001을 링크함")
    assert_error(validate(root), "(링크를 ADR-0004로 옮겨라)")


def test_design_link_to_missing_adr_fails(root: Path) -> None:
    edit(root / D, "adr/0007-route-invoices.md", "adr/0008-gone.md")
    assert_error(validate(root), "없는 ADR 파일을 링크함: adr/0008-gone.md")


def test_other_docs_may_link_superseded_adr(root: Path) -> None:
    """과거 기록(계획·실험 문서)은 대체된 ADR을 링크해도 된다."""
    (root / "docs" / "plans").mkdir()
    (root / "docs" / "plans" / "PLAN-0001.md").write_text(
        "[옛 결정](../adr/0001-ocr-engine.md)\n", encoding="utf-8"
    )
    assert validate(root) == []


# --- 에이전트 안내 문서의 경로 ---


def write(root: Path, rel: str, text: str = "") -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_agent_doc_paths_that_exist_pass(root: Path) -> None:
    write(root, "src/my_project/extract/run.py")
    write(
        root,
        "src/my_project/extract/CLAUDE.md",
        "[run](run.py), `src/my_project/extract/run.py`, [web](https://example.com)\n"
        "요소 `H.1/H.2`, 자리표시 `prompts/vNNN.txt`, 패턴 `src/**`, 조건부 `docs/adr/index.md`\n"
        "```\n[펜스 안](gone.md) `src/my_project/gone.py`\n```\n",
    )
    assert validate(root) == []


def test_agent_doc_missing_paths_fail(root: Path) -> None:
    write(root, "src/my_project/extract/run.py")
    write(root, "AGENTS.md", "[옛 위치](/home/me/proj/AGENTS.md)\n`src/my_project/gone.py`\n")
    errors = validate(root)
    assert_error(errors, "AGENTS.md:1: 없는 경로: /home/me/proj/AGENTS.md")
    assert_error(errors, "AGENTS.md:2: 없는 경로: src/my_project/gone.py")


def test_unfilled_template_docs_are_skipped(root: Path) -> None:
    write(root, "src/.gitkeep")
    write(root, "README.md", "> 이 템플릿을 처음 사용한다면 채운다.\n`src/my_project/extract/`\n")
    assert validate(root) == []


def test_other_worktrees_are_skipped(root: Path) -> None:
    write(root, ".claude/worktrees/old/.git", "gitdir: elsewhere\n")
    write(root, ".claude/worktrees/old/CLAUDE.md", "[없음](gone.md)\n")
    assert validate(root) == []


@pytest.mark.skipif(shutil.which("git") is None, reason="git 필요")
def test_gitignored_paths_pass(root: Path) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    write(root, ".gitignore", "data/\n")
    write(root, "README.md", "[원본 데이터](data/raw.csv)\n")
    assert validate(root) == []
    write(root, "README.md", "[결과](outputs/raw.csv)\n")
    assert_error(validate(root), "README.md:1: 없는 경로: outputs/raw.csv")


# --- Last reviewed ---

REVIEWED = "docs/design.md"
TODAY = dt.date(2026, 12, 21)


def test_reviewed_doc_requires_last_reviewed(root: Path) -> None:
    write(root, REVIEWED, "# 설계\n- Status: Implemented\n\n## 목적\n- Last reviewed: 2026-12-01\n")
    assert_error(
        validate(root, TODAY), f"{REVIEWED}: 머리말에 `- Last reviewed: YYYY-MM-DD`가 없음"
    )


def test_unfilled_review_date_is_skipped(root: Path) -> None:
    write(root, REVIEWED, "# 설계\n- Last reviewed: {YYYY-MM-DD}\n")
    assert run_checks(root, TODAY) == ([], [])


@pytest.mark.parametrize(
    ("value", "expected"),
    [("2026-12-31", "미래 날짜"), ("2026/12/01", "YYYY-MM-DD 형식이 아님")],
)
def test_reviewed_doc_date_must_be_valid(root: Path, value: str, expected: str) -> None:
    write(root, REVIEWED, f"# 설계\n- Last reviewed: {value}\n")
    assert_error(validate(root, TODAY), expected)


def test_old_review_is_a_warning_not_an_error(root: Path) -> None:
    write(root, REVIEWED, "# 설계\n- Last reviewed: 2026-09-22\n")  # 90일 전
    assert run_checks(root, TODAY) == ([], [])
    write(root, REVIEWED, "# 설계\n- Last reviewed: 2026-09-21\n")  # 91일 전
    errors, warnings = run_checks(root, TODAY)
    assert errors == []
    assert warnings == [f"{REVIEWED}: 마지막 확인 2026-09-21, 91일 지남 (기한 90일)"]
    assert "확인 기한이 지난 문서" in issue_report(errors, warnings)


# --- CLI ---


def test_main_exit_code_and_report(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(root)]) == 0
    assert "문서 검증 통과: ADR 3개, 설계 문서 1개" in capsys.readouterr().out

    edit(root / A7, "- Status: Accepted", "- Status: Done")
    assert main([str(root)]) == 1
    out = capsys.readouterr().out
    assert "0007-route-invoices.md: status" in out
    assert "문서 검증 실패: 오류 1건" in out


def test_report_mode(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(root), "--report"]) == 0
    assert capsys.readouterr().out == ""

    edit(root / A7, "- Status: Accepted", "- Status: Done")
    assert main([str(root), "--report"]) == 0
    out = capsys.readouterr().out
    assert "## 검증 오류" in out
    assert "0007-route-invoices.md: status" in out
