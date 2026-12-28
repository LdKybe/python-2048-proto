"""1回のゲームの動き（game.Game）。"""

import random
from collections import Counter
from dataclasses import replace

import pytest

from python2048.rules import Direction, move
from python2048.store import MemoryStore

ARROWS = {
    "ArrowLeft": Direction.LEFT,
    "ArrowRight": Direction.RIGHT,
    "ArrowUp": Direction.UP,
    "ArrowDown": Direction.DOWN,
}


# 種 0 の乱数で始めたゲームに、2048 のタイルを作るキーの並び（L、R、U、D）。
# 乱数を呼ぶ順（design.md の Design Decisions）が変わると、合わなくなる。
SEED_TO_2048 = 0
KEYS_TO_2048 = (
    "DULUULUDULUUURULLULULUULUUUUULUURUULLLLURULUDURULLDUULDURULRUURLULULULDUULURLURU"
    "DULURURURLUUURUULUURUDUULLRULRULURLULURLLUURRURLURRLURLLURULURURURURRRULULURUURU"
    "DUULURURRDUDURULRULULULRRUDURRUULRULURURURURRURURURURULUURULRUULLRUUURRULLLURURU"
    "RULULLLRURULULLLRUURULUULURULURUDURULRULURURUULRURULLRULLLULRURURUUURURRULDURUUR"
    "ULUURUUUULRULRUURUURLUUURURURURULULLRURRURULULUULULRULDUURURRULRUULURUURUURULRRU"
    "RULLRUURLRURULURRUURLLRLULURRURUURRURRLRULULRULUUULRUULURULURULLURURULRURULLLLUL"
    "LLLRURURURUULLLULULRURLUURURURULURURURUULRURULULURULULRRDURUUULRRULURUURULRUUURR"
    "ULRURUUURRUUUULRURLRURLURULLUUDULLURULURURUULRLRLULRURUULLULRULURRURUULRUURURUUL"
    "RURURLUUUUURRLURULRRUURRUURURLLULRUURURULRUULULLULUDULLLRULRLURURRLULDURURURURUR"
    "URUULUULURUURLURUURULURULRUULRUURLUURUULULUURURLUURUUULULRUUURRUULRUUUULLUURLUUL"
    "UULRLUULLRURRURLURLURULLLURLURULRURULULUULURRUUULURRLRUULULURLRLURUURRLRURURUULR"
    "RUURURURLURRULLRUURULRULRUUULUURURRLULUULLLURRRULLL"
)


def tiles(cells):
    """タイルの位置と数字。"""
    return {position: value for position, value in enumerate(cells) if value}


def play_to_the_end(game, seed):
    """ゲームオーバーまで遊び、最後の View を返す。"""
    for _, _, view in presses(game, seed):
        pass
    assert view.game_over
    return view


def is_stuck(cells):
    """空きも、上下左右に隣り合う同じ数字もない。"""
    beside = [(i, i + 1) for i in range(16) if i % 4 < 3] + [(i, i + 4) for i in range(12)]
    return 0 not in cells and all(cells[a] != cells[b] for a, b in beside)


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


# ゲームオーバー


def test_game_is_over_exactly_when_no_tile_can_move(new_seeded_game):
    for seed in range(20):
        ended = 0
        for _, _, view in presses(new_seeded_game(seed), seed):
            assert view.game_over == view.game_over_shown == is_stuck(view.cells)
            ended += view.game_over
        assert ended == 1


@pytest.mark.parametrize("closed", [False, True])
def test_arrow_keys_do_nothing_after_game_over(new_seeded_game, closed):
    game = new_seeded_game()
    play_to_the_end(game, seed=0)
    view = game.close_game_over() if closed else game.view()
    for key in ARROWS:
        assert game.press(key) == view


def test_closing_game_over_only_hides_the_message(new_seeded_game):
    game = new_seeded_game()
    over = play_to_the_end(game, seed=0)
    assert over.game_over_shown
    closed = game.close_game_over()
    assert closed == replace(over, game_over_shown=False)
    assert game.view() == closed


def test_game_goes_on_after_a_2048_tile(new_seeded_game):
    game = new_seeded_game(SEED_TO_2048)
    names = {direction.value: key for key, direction in ARROWS.items()}
    for letter in KEYS_TO_2048:
        view = game.press(names[letter])
    assert 2048 in view.cells
    assert (view.game_over, view.game_over_shown) == (False, False)
    assert game.press("ArrowLeft").cells != view.cells


# 新しいゲーム


def test_new_game_while_playing_discards_the_board_and_score(new_seeded_game):
    game = new_seeded_game()
    for _, _, view in presses(game, seed=0):
        if view.score > 100:
            break
    new = game.new_game()
    assert len(tiles(new.cells)) == 2
    assert (new.score, new.best) == (0, view.best)
    assert new.best > 100


@pytest.mark.parametrize("closed", [False, True])
def test_new_game_after_game_over_can_be_played(new_seeded_game, closed):
    game = new_seeded_game()
    over = play_to_the_end(game, seed=0)
    if closed:
        game.close_game_over()
    new = game.new_game()
    assert len(tiles(new.cells)) == 2
    assert (new.score, new.best) == (0, over.best)
    assert (new.game_over, new.game_over_shown) == (False, False)
    assert play_to_the_end(game, seed=1).score > 0


# 最高記録


def test_best_score_follows_the_score_only_when_it_is_exceeded(new_seeded_game):
    # 「0100」は、書き直されれば「100」以外になる。書き直されない間は、そのまま残る。
    store = MemoryStore("0100")
    game = new_seeded_game(store=store)
    kept = exceeded = 0
    assert game.view().best == 100
    for _, _, view in presses(game, seed=0):
        if view.score <= 100:
            kept += 1
            assert (view.best, store.read()) == (100, "0100")
        else:
            exceeded += 1
            assert (view.best, store.read()) == (view.score, str(view.score))
    assert kept and exceeded


def test_best_score_changes_from_one_point_above_it(new_seeded_game):
    first_score = next(after.score for _, _, after in presses(new_seeded_game(), seed=0)
                       if after.score)
    for saved, kept in [(first_score, f"0{first_score}"), (first_score - 1, str(first_score))]:
        store = MemoryStore(f"0{saved}")
        for _, _, view in presses(new_seeded_game(store=store), seed=0):
            if view.score:
                break
        assert (view.score, view.best, store.read()) == (first_score, first_score, kept)


def test_best_score_is_not_rewritten_in_a_later_lower_game(new_seeded_game):
    store = MemoryStore()
    game = new_seeded_game(store=store)
    best = play_to_the_end(game, seed=0).best
    game.new_game()
    view = game.press("ArrowLeft")
    assert view.score < best == view.best
    assert store.read() == str(best)


@pytest.mark.parametrize("saved, best", [
    ("1200", 1200), ("0", 0), (None, 0), ("", 0), ("abc", 0), ("-5", 0), ("12.5", 0),
    ("1_000", 0), (" 12", 0), ("１２", 0), ("9" * 5000, 0),
])
def test_saved_best_score_is_read_at_the_start(new_seeded_game, saved, best):
    assert new_seeded_game(store=MemoryStore(saved)).view().best == best
