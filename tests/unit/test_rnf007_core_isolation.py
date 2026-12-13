"""AST audit enforcing RNF-007 (zero OS/IO imports in src/core and src/ports)."""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_TOP_LEVEL_MODULES = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "pathlib",
        "shutil",
        "tempfile",
        "platform",
        "socket",
        "yaml",
        "jsonschema",
        "pandas",
        "matplotlib",
        "seaborn",
        "io",
        "csv",
        "json",
    }
)


def _extract_top_level_imports(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imported.add(node.module.split(".")[0])
    return imported


@pytest.mark.parametrize("layer", ["src/core", "src/ports"])
def test_rnf007_no_forbidden_io_or_os_imports(layer: str) -> None:
    layer_dir = ROOT / layer
    py_files = sorted(layer_dir.rglob("*.py"))
    assert len(py_files) > 0
    for py_file in py_files:
        imported = _extract_top_level_imports(py_file)
        violations = imported & FORBIDDEN_TOP_LEVEL_MODULES
        assert not violations, f"RNF-007 violated in {py_file}: {sorted(violations)}"
        assert "adapters" not in imported and "src.adapters" not in {
            n.module
            for n in ast.walk(ast.parse(py_file.read_text(encoding="utf-8")))
            if isinstance(n, ast.ImportFrom) and n.module
        }, f"DIP violated in {py_file}"
