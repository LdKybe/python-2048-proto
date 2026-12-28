"""1回のゲームの状態。キーとボタンの操作を受けて View を返す。"""

import random
from dataclasses import dataclass

from python2048.rules import SIZE, Cells, Direction, empty_cells, move
from python2048.store import BestScoreStore


@dataclass(frozen=True)
class View:
    cells: Cells  # 長さ 16、空きは 0
    score: int
    best: int
    game_over: bool  # ゲームオーバーになっている
    game_over_shown: bool  # 「ゲームオーバー」の表示を出している


ARROW_KEYS: dict[str, Direction] = {
    "ArrowLeft": Direction.LEFT,
    "ArrowRight": Direction.RIGHT,
    "ArrowUp": Direction.UP,
    "ArrowDown": Direction.DOWN,
}

STARTING_TILES = 2
FOUR_PROBABILITY = 0.1


class Game:
    def __init__(self, rng: random.Random, store: BestScoreStore) -> None:
        self._rng = rng
        self.new_game()

    def press(self, key: str) -> View:
        """矢印キーの方向に動かす。ほかのキーでは何もしない。"""
        direction = ARROW_KEYS.get(key)
        if direction is None:
            return self.view()
        moved, gained = move(self._cells, direction)
        if moved != self._cells:
            self._cells = moved
            self._score += gained
            self._place_tile()
        return self.view()

    def new_game(self) -> View:
        """盤面を捨てて、スコア 0 とタイル2枚から始める。"""
        self._cells: Cells = (0,) * (SIZE * SIZE)
        self._score = 0
        for _ in range(STARTING_TILES):
            self._place_tile()
        return self.view()

    def close_game_over(self) -> View:
        return self.view()

    def view(self) -> View:
        return View(
            cells=self._cells, score=self._score, best=-1,
            game_over=False, game_over_shown=False,
        )

    def _place_tile(self) -> None:
        """空きマスの1つに、新しいタイルを置く。

        乱数は、位置、数字の順に1回ずつ呼ぶ。Lean のモデルとの比較テストが、この順を前提にしている。
        """
        empty = empty_cells(self._cells)
        position = empty[self._rng.randrange(len(empty))]
        value = 4 if self._rng.random() < FOUR_PROBABILITY else 2
        self._cells = (*self._cells[:position], value, *self._cells[position + 1:])
