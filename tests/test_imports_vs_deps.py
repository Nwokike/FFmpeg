"""House gate (DDGS pattern): every direct import is a declared dependency.

Runtime imports must map to `[project].dependencies` (no silent reliance on a
transitive package), and every declared runtime dependency must actually be
imported by `src/` (no dead dependencies). Stdlib and in-repo modules are free.
"""

from __future__ import annotations

import ast
import sys
import tomllib
from pathlib import Path

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


def _declared_runtime() -> dict[str, str]:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for raw in data["project"]["dependencies"]:
        req = Requirement(raw)
        dist = req.name.lower().replace("-", "_")
        out[dist] = raw
    return out


def _local_modules() -> set[str]:
    locals_: set[str] = set()
    for path in SRC.iterdir():
        if path.is_dir():
            locals_.add(path.name)
        elif path.is_file() and path.suffix == ".py":
            locals_.add(path.stem)
    return locals_


def _imported_roots() -> dict[str, list[tuple[str, int]]]:
    imports: dict[str, list[tuple[str, int]]] = {}
    for path in sorted(SRC.rglob("*.py")):
        rel = path.relative_to(ROOT)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module]
            for name in names:
                root = name.split(".", 1)[0]
                imports.setdefault(root, []).append((str(rel), node.lineno))
    return imports


def test_every_third_party_import_is_declared():
    declared = _declared_runtime()
    local = _local_modules()
    imports = _imported_roots()
    stdlib = set(sys.stdlib_module_names)
    # Platform runtime modules provided by Android/Python-for-Android, not pip deps.
    platform_provided = {"jnius"}
    offenders: dict[str, list[str]] = {}
    for root, locations in sorted(imports.items()):
        if root in local or root in stdlib or root in platform_provided:
            continue
        if root not in declared:
            offenders[root] = [f"{p}:{ln}" for p, ln in locations[:6]]
    assert offenders == {}, (
        "undeclared third-party imports in src/ (add to [project].dependencies "
        f"or remove): {offenders}"
    )


def test_every_declared_dependency_is_imported():
    declared = _declared_runtime()
    imports = _imported_roots()
    unused = sorted(dist for dist in declared if dist not in imports)
    assert unused == [], f"declared runtime dependencies not imported by src/: {unused}"


def test_no_known_transitive_only_package_is_imported_directly():
    """Transitive Flet/httpx packages are not ours to import directly."""
    transitive_only = {
        "anyio",
        "certifi",  # declared directly (core/net.py) — kept here as a guard of honesty
        "h11",
        "httpcore",
        "idna",
        "msgpack",
        "oauthlib",
        "repath",
        "six",
        "tzdata",
        "typing_extensions",
    }
    declared = _declared_runtime()
    imports = _imported_roots()
    bad = sorted(root for root in imports if root in transitive_only and root not in declared)
    assert bad == [], f"transitive-only package imported directly: {bad}"
