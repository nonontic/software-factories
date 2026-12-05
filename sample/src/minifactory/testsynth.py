"""Test Synthesizer (C-TESTSYN): acceptance criteria -> unittest source."""
from __future__ import annotations

from .spec import Spec

TEST_FILE = "test_solution.py"
SOLUTION_FILE = "solution.py"


def synthesize(spec: Spec) -> str:
    lines = [
        f'"""Generated acceptance tests for: {spec.title!r}. Do not edit; locked by hash."""',
        "import unittest",
        "",
        "import solution",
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
