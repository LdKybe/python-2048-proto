"""タイルの移動と合体のルール。乱数、保存、画面のことは知らない。

盤面は長さ 16 の並びで、上の行から順に、同じ行の中では左から順に並べる。空きは 0。
"""

from enum import Enum

Cells = tuple[int, ...]


class Direction(Enum):
    LEFT = "L"
    RIGHT = "R"
    UP = "U"
    DOWN = "D"


def move(cells: Cells, direction: Direction) -> tuple[Cells, int]:
    """方向に滑らせて合体させた盤面と、合体でできたタイルの数字の合計を返す。"""
    return (-1,) * 16, -1
