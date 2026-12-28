"""ゲームと Lean のモデル TileMerge の比較。Lean のない環境では失敗する（飛ばさない）。

種を変えた 100 回のゲームを、ゲームオーバーまで遊び、すべての操作をモデルと照らし合わせる。
"""

import random
from collections import Counter
from dataclasses import dataclass

import pytest

from python2048.game import View
from tests.lean_oracle import Oracle

pytestmark = pytest.mark.boundary

SEEDS = range(100)
DIRECTIONS = {"ArrowLeft": "L", "ArrowRight": "R", "ArrowUp": "U", "ArrowDown": "D"}


@dataclass(frozen=True)
class Press:
    seed: int
    direction: str
    before: View
    after: View

    @property
    def gained(self) -> int:
        return self.after.score - self.before.score

    @property
    def changed(self) -> bool:
        return self.after.cells != self.before.cells


@pytest.fixture(scope="module")
def oracle():
    with Oracle() as running:
        yield running


@pytest.fixture
def played(new_seeded_game):
    """100 回のゲームのすべての操作。4種類の結果が、どれも1回は起きている。"""
    print(f"seeds: {SEEDS}")
    presses = []
    for seed in SEEDS:
        game = new_seeded_game(seed)
        keys = random.Random(seed)
        view = game.view()
        while not view.game_over:
            key = keys.choice(list(DIRECTIONS))
            before, view = view, game.press(key)
            presses.append(Press(seed, DIRECTIONS[key], before, view))
    kinds = Counter()
    for press in presses:
        kinds["ゲームオーバー"] += press.after.game_over
        kinds["変わらない操作"] += not press.changed
        kinds["合体あり"] += press.changed and press.gained > 0
        kinds["合体なし"] += press.changed and press.gained == 0
    print(f"kinds: {dict(kinds)}")
    assert len(kinds) == 4 and all(kinds.values())
    assert kinds["ゲームオーバー"] == len(SEEDS)
    return presses


def placed_tile(press, moved):
    """モデルが動かした盤面 moved と、操作の後の盤面を比べ、新しいタイルの位置と数字を返す。"""
    different = [i for i in range(16) if press.after.cells[i] != moved[i]]
    assert len(different) == 1 and moved[different[0]] == 0, press
    return different[0], press.after.cells[different[0]]


def test_move_matches_the_model(oracle, played):
    for press in played:
        moved, gained = oracle.move(press.direction, press.before.cells)
        assert press.gained == gained, press
        assert press.changed == (moved != press.before.cells), press
        if press.changed:
            placed_tile(press, moved)


def test_step_matches_the_model(oracle, played):
    for press in played:
        k, value = 0, 2  # 盤面が変わらない操作では、モデルはどちらも使わない
        if press.changed:
            moved, _ = oracle.move(press.direction, press.before.cells)
            position, value = placed_tile(press, moved)
            k = moved[:position].count(0)
            assert value in (2, 4), press
        assert oracle.step(press.direction, k, value, press.before.cells) == (
            press.after.cells, press.gained), press


def test_game_over_matches_the_model(oracle, played):
    for press in played:
        assert oracle.over(press.before.cells) == press.before.game_over, press
        assert oracle.over(press.after.cells) == press.after.game_over, press
