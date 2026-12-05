from pathlib import Path

import pytest

from minifactory.spec import Spec

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class FakeClock:
    def __init__(self, step=1.0):
        self.t, self.step = 1_000_000.0, step

    def __call__(self):
        self.t += self.step
        return self.t


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture(params=["fizzbuzz", "roman", "slugify"])
def spec(request):
    return Spec.from_file(EXAMPLES / f"{request.param}.json")


@pytest.fixture
def fizz():
    return Spec.from_file(EXAMPLES / "fizzbuzz.json")
