"""Generators: model provider adapter (C-LLM) and agent runtime (C-AGENT).

A Generator turns a Spec (plus feedback from the previous failed attempt) into
candidate source. The mock is deterministic so the whole loop is testable
offline; AnthropicGenerator is optional and only used if a key is configured.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from dataclasses import dataclass, field
from typing import Protocol

from .spec import Spec


class GeneratorError(RuntimeError):
    pass


@dataclass
class Generation:
    source: str
    tokens: int = 0
    extra_files: dict[str, str] = field(default_factory=dict)  # files the agent also wrote


class Generator(Protocol):
    def generate(self, spec: Spec, feedback: str, attempt: int) -> Generation: ...


# function name -> (correct source, plausible-but-buggy source)
CATALOGUE: dict[str, tuple[str, str]] = {
    "fizzbuzz": (
        'def fizzbuzz(n):\n    if n % 15 == 0:\n        return "FizzBuzz"\n'
        '    if n % 3 == 0:\n        return "Fizz"\n    if n % 5 == 0:\n        return "Buzz"\n'
        "    return str(n)\n",
        'def fizzbuzz(n):\n    if n % 3 == 0:\n        return "Fizz"\n'
        '    if n % 5 == 0:\n        return "Buzz"\n    return str(n)\n',
    ),
    "to_roman": (
        "def to_roman(n):\n"
        '    table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),\n'
        '             (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]\n'
        '    out = ""\n    for value, sym in table:\n        while n >= value:\n'
        "            out += sym\n            n -= value\n    return out\n",
        "def to_roman(n):\n"
        '    table = [(1000, "M"), (500, "D"), (100, "C"), (50, "L"), (10, "X"), (5, "V"), (1, "I")]\n'
        '    out = ""\n    for value, sym in table:\n        while n >= value:\n'
        "            out += sym\n            n -= value\n    return out\n",
    ),
    "slugify": (
        'import re\n\n\ndef slugify(text):\n    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")\n',
        'def slugify(text):\n    return text.lower().replace(" ", "-")\n',
    ),
}


class DeterministicMockGenerator:
    """Serves solutions from CATALOGUE.

    buggy_attempts: the first N attempts return the buggy variant (exercises repair).
    script: if given, attempt k returns script[k-1] verbatim (last item repeats) -
            used to inject policy violations, secrets or test tampering.
    """

    def __init__(self, buggy_attempts: int = 0, script: list[Generation | str] | None = None,
                 catalogue: dict[str, tuple[str, str]] | None = None):
        self.buggy_attempts = buggy_attempts
        self.script = script
        self.catalogue = catalogue if catalogue is not None else CATALOGUE
        self.calls = 0
        self.feedback_seen: list[str] = []

    def generate(self, spec: Spec, feedback: str, attempt: int) -> Generation:
        self.calls += 1
        self.feedback_seen.append(feedback)
        if self.script:
            item = self.script[min(attempt, len(self.script)) - 1]
            return item if isinstance(item, Generation) else Generation(item, tokens=50)
        parts = []
        for fn in spec.functions():
            if fn not in self.catalogue:
                raise GeneratorError(f"mock catalogue has no solution for {fn!r}")
            good, bad = self.catalogue[fn]
            parts.append(bad if attempt <= self.buggy_attempts else good)
        return Generation("\n\n".join(parts), tokens=100)


class AnthropicGenerator:
    """Optional real model via the Messages API (urllib only). Needs ANTHROPIC_API_KEY."""

    URL = "https://api.anthropic.com/v1/messages"

    def __init__(self, model: str = "claude-sonnet-5-5", api_key: str | None = None, timeout: int = 60):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise GeneratorError("ANTHROPIC_API_KEY is not set")
        self.model, self.timeout = model, timeout

    @staticmethod
    def build_prompt(spec: Spec, feedback: str) -> str:
        examples = "\n".join(f"- {c.function}({', '.join(map(repr, c.inputs))}) == {c.expected!r}"
                             for c in spec.criteria)
        prompt = (f"Write a Python 3 module (standard library only, no network, no subprocess, "
                  f"no eval/exec) for: {spec.title}.\n{spec.description}\nIt must satisfy:\n{examples}\n"
                  "Reply with only the module source in one ```python block.")
        if feedback:
            prompt += f"\n\nYour previous attempt failed:\n{feedback}\nFix it."
        return prompt

    @staticmethod
    def extract_code(text: str) -> str:
        m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
        return (m.group(1) if m else text).strip() + "\n"

    def generate(self, spec: Spec, feedback: str, attempt: int) -> Generation:
        body = json.dumps({"model": self.model, "max_tokens": 2048,
                           "messages": [{"role": "user", "content": self.build_prompt(spec, feedback)}]})
        req = urllib.request.Request(
            self.URL, data=body.encode(), method="POST",
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
                data = json.load(resp)
        except OSError as exc:
            raise GeneratorError(f"API call failed: {exc}") from exc
        text = "".join(b.get("text", "") for b in data.get("content", []))
        usage = data.get("usage", {})
        return Generation(self.extract_code(text),
                          tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0))
