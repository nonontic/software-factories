"""Test Synthesizer (C-TESTSYN): acceptance criteria -> unittest source."""
from __future__ import annotations

import ast

from .spec import Spec

TEST_FILE = "test_solution.py"
SOLUTION_FILE = "solution.py"


def _prov(spec: Spec) -> dict[str, str]:
    return {f"test_{i:03d}_{c.function}": spec.criterion_id(i - 1)
            for i, c in enumerate(spec.criteria, 1)}


def provenance_of(test_source: str) -> dict[str, str]:
    """Parse the PROVENANCE map out of synthesized test source (empty if absent)."""
    try:
        tree = ast.parse(test_source)
    except SyntaxError:
        return {}
    for node in tree.body:
        if (isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PROVENANCE"
                                                 for t in node.targets)):
            try:
                return dict(ast.literal_eval(node.value))
            except (ValueError, TypeError):
                return {}
    return {}


def test_names_of(test_source: str) -> list[str]:
    """Names of test_* methods/functions defined in the source."""
    try:
        tree = ast.parse(test_source)
    except SyntaxError:
        return []
    return [n.name for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]


def synthesize(spec: Spec) -> str:
    lines = [
        f'"""Generated acceptance tests for: {spec.title!r}. Do not edit; locked by hash."""',
        "import unittest",
        "",
        "import solution",
        "",
        "",
        "# Oracle provenance: test method -> acceptance criterion id it derives from.",
        f"PROVENANCE = {_prov(spec)!r}",
        "",
        "",
        "class AcceptanceTests(unittest.TestCase):",
    ]
    for i, c in enumerate(spec.criteria, 1):
        args = ", ".join(repr(a) for a in c.inputs)
        lines += [
            f"    def test_{i:03d}_{c.function}(self):",
            f"        self.assertEqual(solution.{c.function}({args}), {c.expected!r})",
            "",
        ]
    lines += ['if __name__ == "__main__":', "    unittest.main()", ""]
    return "\n".join(lines)
