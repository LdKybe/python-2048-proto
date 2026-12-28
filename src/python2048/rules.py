"""タイルの移動と合体のルール。乱数、保存、画面のことは知らない。

盤面は長さ 16 の並びで、上の行から順に、同じ行の中では左から順に並べる。空きは 0。
"""

from enum import Enum

Cells = tuple[int, ...]
SIZE = 4


class Direction(Enum):
    LEFT = "L"
    RIGHT = "R"
    UP = "U"
    DOWN = "D"


def _line_positions(direction: Direction) -> list[list[int]]:
    """各列のマスの位置を、移動の方向の端に近い方から順に並べる。"""
    rows = [[SIZE * row + column for column in range(SIZE)] for row in range(SIZE)]
    columns = [list(column) for column in zip(*rows)]
    match direction:
        case Direction.LEFT:
            return rows
        case Direction.RIGHT:
            return [row[::-1] for row in rows]
        case Direction.UP:
            return columns
        case Direction.DOWN:
            return [column[::-1] for column in columns]


def _slide(line: list[int]) -> tuple[list[int], int]:
    """1列を先頭の方向に滑らせる。先頭に近いタイルから順に、1枚につき1回だけ合体させる。"""
    tiles = [value for value in line if value]
    slid: list[int] = []
    gained = 0
    while tiles:
        value = tiles.pop(0)
        if tiles and tiles[0] == value:
            value += tiles.pop(0)
            gained += value
        slid.append(value)
    return slid + [0] * (len(line) - len(slid)), gained


def _check(cells: Cells) -> None:
    if len(cells) != SIZE * SIZE or any(value < 0 for value in cells):
        raise ValueError(f"盤面は 0 以上の数 {SIZE * SIZE} 個です: {cells}")


def move(cells: Cells, direction: Direction) -> tuple[Cells, int]:
    """方向に滑らせて合体させた盤面と、合体でできたタイルの数字の合計を返す。"""
    _check(cells)
    moved = [0] * len(cells)
    gained = 0
    for positions in _line_positions(direction):
        line, points = _slide([cells[position] for position in positions])
        gained += points
        for position, value in zip(positions, line):
            moved[position] = value
    return tuple(moved), gained


def empty_cells(cells: Cells) -> list[int]:
    """空きマスの位置（0..15）を小さい順に返す。"""
    _check(cells)
    return [position for position, value in enumerate(cells) if value == 0]


def is_game_over(cells: Cells) -> bool:
    """空きがなく、上下左右に隣り合う同じ数字もないとき True。"""
    if empty_cells(cells):
        return False
    lines = _line_positions(Direction.LEFT) + _line_positions(Direction.UP)
    return all(
        cells[here] != cells[there]
        for positions in lines
        for here, there in zip(positions, positions[1:])
    )
