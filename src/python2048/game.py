"""1回のゲームの状態。キーとボタンの操作を受けて View を返す。"""

import random
from dataclasses import dataclass

from python2048.rules import Cells, Direction, move
from python2048.store import BestScoreStore


@dataclass(frozen=True)
class View:
    cells: Cells  # 長さ 16、空きは 0
    score: int
    best: int
    game_over: bool  # ゲームオーバーになっている
    game_over_shown: bool  # 「ゲームオーバー」の表示を出している


class Game:
    def __init__(self, rng: random.Random, store: BestScoreStore) -> None:
        self._cells: Cells = (-1,) * 16

    def press(self, key: str) -> View:
        self._cells, _ = move(self._cells, Direction.LEFT)
        return self.view()

    def new_game(self) -> View:
        return self.view()

    def close_game_over(self) -> View:
        return self.view()

    def view(self) -> View:
        return View(cells=self._cells, score=-1, best=-1, game_over=False, game_over_shown=False)
