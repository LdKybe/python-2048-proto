"""1回のゲームの動き（game.Game）。"""

import random
from collections import Counter

import pytest

from python2048.rules import Direction, move

ARROWS = {
    "ArrowLeft": Direction.LEFT,
    "ArrowRight": Direction.RIGHT,
    "ArrowUp": Direction.UP,
    "ArrowDown": Direction.DOWN,
}


def tiles(cells):
    """タイルの位置と数字。"""
    return {position: value for position, value in enumerate(cells) if value}


def started(game):
    """始まったばかりのゲームの View。タイルは2枚。"""
    view = game.view()
    assert len(tiles(view.cells)) == 2
    return view


def presses(game, seed, limit=2000):
    """種を固定した乱数で選んだ矢印キーで、ゲームオーバーまで遊ぶ。(キー, 前の View, 後の View) を返す。"""
    keys = random.Random(seed)
    before = started(game)
    for _ in range(limit):
        if before.game_over:
            return
        key = keys.choice(list(ARROWS))
        after = game.press(key)
        yield key, before, after
        before = after


# 開始


def test_a_game_starts_with_two_tiles_and_no_score(new_seeded_game):
    view = started(new_seeded_game())
    assert set(tiles(view.cells).values()) <= {2, 4}
    assert (view.score, view.game_over, view.game_over_shown) == (0, False, False)


def test_starting_tiles_are_spread_over_the_whole_board(new_seeded_game):
    places = Counter()
    for seed in range(200):
        game = new_seeded_game(seed)
        for view in (game.view(), game.new_game()):
            assert len(tiles(view.cells)) == 2
            places.update(tiles(view.cells).keys())
    assert set(places) == set(range(16))


# 操作


@pytest.mark.parametrize("key", ARROWS)
def test_arrow_key_moves_tiles_and_adds_one_only_when_the_board_changes(new_seeded_game, key):
    changed = unchanged = 0
    for seed in range(50):
        game = new_seeded_game(seed)
        before = started(game)
        for _ in range(4):
            after = game.press(key)
            moved, gained = move(before.cells, ARROWS[key])
            if moved == before.cells:
                unchanged += 1
                assert after == before
            else:
                changed += 1
                added = {place: value for place, value in tiles(after.cells).items()
                         if tiles(moved).get(place) != value}
                assert len(added) == 1
                [(place, value)] = added.items()
                assert moved[place] == 0 and value in (2, 4)
                assert len(tiles(after.cells)) == len(tiles(moved)) + 1
                assert after.score == before.score + gained
            before = after
    assert changed and unchanged


@pytest.mark.parametrize("key", ["a", " ", "Enter", "left", "Arrowleft", ""])
def test_other_keys_do_nothing(new_seeded_game, key):
    game = new_seeded_game()
    before = started(game)
    assert game.press(key) == before
    assert game.view() == before


def test_score_is_the_sum_of_merged_tiles(new_seeded_game):
    game = new_seeded_game(1)
    total = 0
    for key, before, after in presses(game, seed=1):
        total += move(before.cells, ARROWS[key])[1]
        assert after.score == total
    assert total > 0


def test_one_new_tile_in_ten_is_a_four(new_seeded_game):
    placed = Counter()
    seed = 0
    while placed.total() < 20000:
        game = new_seeded_game(seed)
        placed.update(tiles(game.view().cells).values())
        for key, before, after in presses(game, seed):
            moved, _ = move(before.cells, ARROWS[key])
            if moved != before.cells:
                placed.update(value for old, value in zip(moved, after.cells) if old != value)
        seed += 1
    assert set(placed) == {2, 4}
    assert 0.09 <= placed[4] / placed.total() <= 0.11
