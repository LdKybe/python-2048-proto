"""ゲームと Lean のモデル TileMerge の比較。Lean のない環境では失敗する（飛ばさない）。"""

import pytest

from tests.lean_oracle import Oracle

pytestmark = pytest.mark.boundary


@pytest.fixture(scope="module")
def oracle():
    with Oracle() as running:
        yield running


def test_oracle_answers(oracle):
    cells = (2, 2, 4, 0) + (0,) * 12
    assert oracle.move("L", cells) == ((4, 4, 0, 0) + (0,) * 12, 4)
    assert oracle.over(cells) is False
    assert oracle.over((2, 4, 2, 4, 4, 2, 4, 2) * 2) is True
