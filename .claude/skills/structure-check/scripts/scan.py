"""저장소의 구조 문제 "후보"를 센다. 읽기만 하고 아무것도 고치지 않는다.

사용: python3 scan.py <저장소> [--skip 경로]... [--keep 경로]... [--json]
보고에서 뺄 곳은 <저장소>/.claude/structure-check.json의 "skip"과 그 안의 예외 "keep"에 적는다.
호출한 곳은 뺀 구역까지 포함해 저장소 전체에서 찾는다. 표준 라이브러리와 git만 쓴다.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

MIN_COMMITS = 30  # 이보다 이력이 적으면 "커지는 함수"를 세지 않는다
LONG = 60  # 커지는 함수로 볼 최소 줄 수
GROWTH = 1.3  # 첫 길이 대비 최소 배율
MIN_SAME = 5  # 본문이 같은 함수로 볼 최소 줄 수
SKIP_NAMES = {"archive", "legacy"}
SETTINGS = ".claude/structure-check.json"
CONFIG_SUFFIXES = set(".toml .cfg .ini .yaml .yml .json .ipynb .sh .js .ts .tsx .html".split())
CONFIG_NAMES = {"Makefile", "Dockerfile", "Procfile", "Justfile"}

Func = (ast.FunctionDef, ast.AsyncFunctionDef)


class Item(NamedTuple):
    """후보 하나. note에는 부르는 곳이나 길이 이력을 적는다."""

    path: str
    line: int
    name: str
    size: int
    note: str = ""

    def __str__(self) -> str:
        return f"{self.path}:{self.line} {self.name} ({self.size}줄){self.note}"

    @property
    def key(self) -> str:
        """줄 번호는 다른 수정에도 바뀌므로 넣지 않는다."""
        return f"{self.path}::{self.name}"


def git(root: Path, *args: str) -> str:
    cmd = ["git", "--no-optional-locks", "-C", str(root), *args]
    return subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace").stdout


def is_test(path: str) -> bool:
    p = Path(path)
    return bool({"tests", "test"} & set(p.parts[:-1])) or p.name.startswith(("test_", "conftest"))


def under(path: str, prefixes: list[str]) -> bool:
    return any(path == p or path.startswith(p + "/") for p in prefixes)


def module_name(path: str) -> str:
    return path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")


def functions(node: ast.AST, prefix: str = "", cls: ast.ClassDef | None = None):
    """(이름, 함수, 속한 클래스). 함수 안의 함수는 보지 않는다."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, Func):
            yield prefix + child.name, child, cls
        elif isinstance(child, ast.ClassDef):
            yield from functions(child, f"{prefix}{child.name}.", child)


def length(func: ast.AST) -> int:
    return func.end_lineno - func.lineno + 1


def docstring_ids(tree: ast.AST) -> set[int]:
    """설명 글(문장 하나로만 놓인 문자열)은 호출의 근거가 아니다."""
    return {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}


class References:
    """저장소 전체에서 이름이 쓰인 곳을 모은다."""

    def __init__(self, trees: dict[str, ast.Module]) -> None:
        self.modules = {module_name(f): f for f in trees}
        self.parts = {part for m in self.modules for part in m.split(".")}
        self.names: dict[tuple[str, str], list[int]] = defaultdict(list)  # (파일, 이름) → 줄
        self.imported: dict[tuple[str, str], set[str]] = defaultdict(set)  # (정의 파일, 이름)
        self.starred: dict[str, set[str]] = defaultdict(set)  # 정의 파일 → import * 한 파일
        # 이름 → (쓴 파일, 줄, 정의 파일 후보). 후보를 모르면 None이고 어느 함수든 부른 것으로 본다
        self.attrs: dict[str, list[tuple[str, int, set[str] | None]]] = defaultdict(list)
        self.strings: dict[str, set[str]] = defaultdict(set)
        for path, tree in trees.items():
            self._collect(path, tree)

    def files_of(self, dotted: str) -> set[str]:
        """import 경로와 끝이 같은 모듈 파일. src/를 붙여 쓰든 아니든 맞는다."""
        return {f for m, f in self.modules.items() if m == dotted or m.endswith("." + dotted)}

    def _collect(self, path: str, tree: ast.Module) -> None:
        docs = docstring_ids(tree)
        bound = self._bind_imports(path, tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                self.names[path, node.id].append(node.lineno)
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                targets = self._targets(node.value, bound)
                if targets != set():
                    self.attrs[node.attr].append((path, node.lineno, targets))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if id(node) not in docs:
                    for word in re.findall(r"[^\W\d]\w*", node.value):
                        self.strings[word].add(path)

    def _bind_imports(self, path: str, tree: ast.Module) -> dict[str, tuple[str, bool]]:
        """이 파일에서 이름 → (import 경로, `import x` 꼴인가)."""
        bound: dict[str, tuple[str, bool]] = {}
        package = path.removesuffix(".py").split("/")[:-1]
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    full = a.name if a.asname else a.name.split(".")[0]
                    bound[a.asname or full] = (full, True)
            elif isinstance(node, ast.ImportFrom):
                base = package[: len(package) - node.level + 1] if node.level else []
                module = ".".join([*base, *([node.module] if node.module else [])])
                for a in node.names:
                    for target in self.files_of(module):
                        if a.name == "*":
                            self.starred[target].add(path)
                        else:
                            self.imported[target, a.name].add(path)
                    bound[a.asname or a.name] = (f"{module}.{a.name}", False)
        return bound

    def _targets(self, value: ast.expr, bound: dict[str, tuple[str, bool]]) -> set[str] | None:
        """`value.이름`이 가리키는 파일들. 모르면 None, 저장소 밖 모듈이면 빈 집합."""
        chain: list[str] = []
        while isinstance(value, ast.Attribute):
            chain.insert(0, value.attr)
            value = value.value
        if not isinstance(value, ast.Name) or value.id not in bound:
            return None
        root, is_module = bound[value.id]
        found = self.files_of(".".join([root, *chain]))
        if found:
            return found
        return set() if is_module and root.split(".")[0] not in self.parts else None

    def callers(self, path: str, func: ast.AST) -> set[str]:
        """이 함수를 쓰는 파일들. 자기 안에서 자기를 부른 것은 뺀다."""

        def outside(file: str, line: int) -> bool:
            return file != path or not func.lineno <= line <= func.end_lineno

        name = func.name
        found = self.imported[path, name] | self.starred[path]
        if any(outside(path, line) for line in self.names[path, name]):
            found = found | {path}
        return found | {
            file
            for file, line, targets in self.attrs[name]
            if (targets is None or path in targets) and outside(file, line)
        }


def config_words(root: Path) -> dict[str, set[str]]:
    """설정·스크립트 파일에 나온 낱말 → 파일. 비밀값 파일은 열지 않는다."""
    words: dict[str, set[str]] = defaultdict(set)
    for path in filter(None, git(root, "ls-files", "-z").split("\0")):
        p = Path(path)
        if "secrets" in p.parts or p.name.startswith(".env") or not (root / p).is_file():
            continue
        if p.suffix in CONFIG_SUFFIXES or p.name in CONFIG_NAMES:
            for word in re.findall(r"[^\W\d]\w*", (root / p).read_text("utf-8", "replace")):
                words[word].add(path)
    return words


def find_unused(
    root: Path, trees: dict[str, ast.Module], targets: list[str]
) -> tuple[dict[str, list[Item]], Counter[str]]:
    refs, config = References(trees), config_words(root)
    excluded: Counter[str] = Counter()
    found: dict[str, list[Item]] = {"unused": [], "tests_only": [], "held": []}
    for path in targets:
        for name, func, cls in functions(trees[path]):
            callers = refs.callers(path, func)
            if any(not is_test(c) for c in callers):
                continue
            if func.name.startswith("__"):
                excluded["특수 메서드"] += 1
            elif func.decorator_list:
                excluded["데코레이터가 붙은 함수"] += 1
            elif cls and cls.bases:
                excluded["상속받은 클래스의 메서드"] += 1
            else:
                item = Item(path, func.lineno, name, length(func))
                places = sorted(refs.strings[func.name] | config[func.name])
                if places:
                    label = "테스트만 부름" if callers else "부르는 곳 없음"
                    note = f" [{label}] ← {', '.join(places[:3])}"
                    found["held"].append(item._replace(note=note))
                elif callers:
                    note = f" ← {', '.join(sorted(callers)[:3])}"
                    found["tests_only"].append(item._replace(note=note))
                else:
                    found["unused"].append(item)
    return found, excluded


def commit_count(root: Path) -> int:
    return int(git(root, "rev-list", "--count", "HEAD").strip() or 0)


def find_growing(root: Path, trees: dict[str, ast.Module], targets: list[str]) -> list[Item]:
    now = {
        (path, name): func
        for path in targets
        for name, func, _ in functions(trees[path])
        if length(func) >= LONG
    }
    # 시점을 골라 뽑으면 커밋 하나에 결과가 바뀐다. 그 파일을 고친 커밋을 모두 본다
    history: dict[tuple[str, str], list[int]] = defaultdict(list)
    for path in sorted({p for p, _ in now}):
        for rev in git(root, "log", "--reverse", "--format=%H", "--", path).split():
            try:
                old = ast.parse(git(root, "show", f"{rev}:{path}"))
            except (SyntaxError, ValueError):
                continue
            for name, size in {n: length(f) for n, f, _ in functions(old)}.items():
                if (path, name) in now:
                    history[path, name].append(size)
    grown = []
    for (path, name), func in now.items():
        size = length(func)
        sizes = [*history[path, name], size]
        ups = sum(sizes[i] > sizes[i - 1] for i in range(1, len(sizes)))
        if ups >= 2 and size >= sizes[0] * GROWTH:
            steps = [s for i, s in enumerate(sizes) if i == 0 or s != sizes[i - 1]]
            note = f": {' → '.join(map(str, steps))}"
            grown.append((sizes[0] - size, Item(path, func.lineno, name, size, note)))
    return [item for _, item in sorted(grown)]


def find_identical(trees: dict[str, ast.Module], targets: list[str]) -> list[list[Item]]:
    groups: dict[str, list[Item]] = defaultdict(list)
    for path in targets:
        docs = docstring_ids(trees[path])
        for name, func, _ in functions(trees[path]):
            body = [s for s in func.body if not (isinstance(s, ast.Expr) and is_text(s, docs))]
            if length(func) >= MIN_SAME and body:
                key = "".join(ast.dump(s) for s in body)
                groups[key].append(Item(path, func.lineno, name, length(func)))
    return sorted(g for g in groups.values() if len(g) > 1)


def is_text(stmt: ast.Expr, docs: set[int]) -> bool:
    return id(stmt.value) in docs and isinstance(stmt.value, ast.Constant)


def show(title: str, rows: list[str]) -> None:
    print(f"\n== {title}: {len(rows)}개")
    for row in rows:
        print(f"  {row}")


def print_json(root: Path, trees: dict[str, ast.Module], targets: list[str]) -> None:
    """주간 알림 훅이 지난번과 비교할 수 있게 {검사: {후보: 줄 수}}로 출력한다."""
    found, _ = find_unused(root, trees, targets)
    enough = commit_count(root) >= MIN_COMMITS
    growing = find_growing(root, trees, targets) if enough else []
    result = {
        "unused": {i.key: i.size for i in found["unused"]},
        "tests_only": {i.key: i.size for i in found["tests_only"]},
        "growing": {i.key: i.size for i in growing},
        "identical": {
            " = ".join(i.key for i in group): group[0].size
            for group in find_identical(trees, targets)
        },
    }
    print(json.dumps(result, ensure_ascii=False))


def print_report(root: Path, trees: dict[str, ast.Module], targets: list[str]) -> None:
    found, excluded = find_unused(root, trees, targets)
    show("1. 부르는 곳이 없는 함수", list(map(str, found["unused"])))
    show("2. 테스트만 부르는 함수", list(map(str, found["tests_only"])))
    show(
        "1·2 보류: 이름이 문자열이나 설정 파일에 나와 이름으로 불릴 수 있음",
        list(map(str, found["held"])),
    )
    detail = ", ".join(f"{k} {v}개" for k, v in sorted(excluded.items())) or "없음"
    print(f"  (판단하지 않고 뺀 것: {detail})")

    title = f"3. 계속 커지는 함수 ({LONG}줄 이상, 2번 이상 늘고, {GROWTH}배 이상)"
    commits = commit_count(root)
    if commits < MIN_COMMITS:
        print(f"\n== {title}\n  이력 부족: 커밋 {commits}개 (기준 {MIN_COMMITS}개). 세지 않음")
    else:
        show(title, list(map(str, find_growing(root, trees, targets))))
        print("  (옮기거나 이름을 바꾼 함수는 이력이 끊긴다)")

    groups = find_identical(trees, targets)
    show("4. 본문이 같은 함수 (참고만)", [" = ".join(map(str, g)) for g in groups])


def load_settings(root: Path) -> tuple[list[str], list[str]]:
    path = root / SETTINGS
    data = json.loads(path.read_text("utf-8")) if path.is_file() else {}
    return data.get("skip", []), data.get("keep", [])


def main() -> None:
    parser = argparse.ArgumentParser(description="구조 문제 후보를 센다 (읽기 전용)")
    parser.add_argument("root", type=Path)
    parser.add_argument("--skip", action="append", default=[], help="보고에서 더 뺄 폴더·파일")
    parser.add_argument("--keep", action="append", default=[], help="뺀 구역 안에서 예외로 볼 것")
    parser.add_argument("--json", action="store_true", help="주간 알림 훅용 출력")
    args = parser.parse_args()
    top = git(args.root, "rev-parse", "--show-toplevel").strip()
    if not top:
        parser.error(f"git 저장소가 아니다: {args.root}")
    root = Path(top)
    saved_skip, saved_keep = load_settings(root)
    skip = [p.strip("/") for p in saved_skip + args.skip]
    keep = [p.strip("/") for p in saved_keep + args.keep]

    listed = git(root, "ls-files", "-z", "-co", "--exclude-standard", "--", "*.py").split("\0")
    trees, broken = {}, []
    for f in sorted({f for f in listed if f and (root / f).is_file()}):
        try:
            trees[f] = ast.parse((root / f).read_text("utf-8"))
        except (SyntaxError, ValueError) as error:
            broken.append(f"{f}: {type(error).__name__}")

    def in_scope(f: str) -> bool:
        if under(f, keep):
            return True
        parts = Path(f).parts
        hidden = any(p.startswith(".") for p in parts)  # .claude/ 같은 도구 폴더
        return not (hidden or is_test(f) or under(f, skip) or SKIP_NAMES & set(parts))

    targets = [f for f in trees if in_scope(f)]
    if args.json:
        print_json(root, trees, targets)
        return
    print(f"기준 커밋: {git(root, 'log', '-1', '--format=%h %cs').strip() or '없음'}")
    print(f"읽은 .py {len(trees)}개 중 보고 대상 {len(targets)}개 (테스트·보관 구역 제외)")
    print(f"뺀 구역: {', '.join(skip) or '없음'} / 그 안의 예외: {', '.join(keep) or '없음'}")
    missing = [p for p in skip + keep if not (root / p).exists()]
    if missing:
        print(f"주의: 뺄 구역에 적힌 없는 경로: {', '.join(missing)}")
    print_report(root, trees, targets)
    if broken:
        show("확인 못 함: 읽지 못한 파일 (이 파일이 부르는 함수가 1번에 잘못 나올 수 있다)", broken)


if __name__ == "__main__":
    main()
