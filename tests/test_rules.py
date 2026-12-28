"""タイルの移動と合体のルール（rules.move）。"""

import pytest

from python2048.rules import Direction, move

EMPTY = (0, 0, 0, 0)

# 移動の方向の端から順に並べた1列と、動かした後の列、加わる点数
LINES = [
    pytest.param((2, 2, 2, 2), (4, 4, 0, 0), 8, id="2組が合体し、できた4は合体しない"),
    pytest.param((2, 2, 2, 0), (4, 2, 0, 0), 4, id="3枚並ぶと端に近い2枚が合体する"),
    pytest.param((4, 4, 8, 0), (8, 8, 0, 0), 8, id="合体でできた8は隣の8と合体しない"),
    pytest.param((2, 0, 0, 2), (4, 0, 0, 0), 4, id="離れたタイルが滑って合体する"),
    pytest.param((0, 0, 2, 4), (2, 4, 0, 0), 0, id="違う数字は合体せず端まで滑る"),
    pytest.param((2, 4, 2, 4), (2, 4, 2, 4), 0, id="動かせない列は変わらない"),
    pytest.param((1024, 1024, 0, 0), (2048, 0, 0, 0), 2048, id="1024どうしは2048になる"),
]


def row_board(row, index):
    rows = [EMPTY] * 4
    rows[index] = tuple(row)
    return sum(rows, ())


def column_board(column, index):
    cells = [0] * 16
    cells[index::4] = column
    return tuple(cells)


@pytest.mark.parametrize("index", range(4))
@pytest.mark.parametrize("line, moved, gained", LINES)
def test_line_moves_toward_each_edge(line, moved, gained, index):
    assert move(row_board(line, index), Direction.LEFT) == (row_board(moved, index), gained)
    assert move(row_board(line[::-1], index), Direction.RIGHT) == (
        row_board(moved[::-1], index), gained)
    assert move(column_board(line, index), Direction.UP) == (column_board(moved, index), gained)
    assert move(column_board(line[::-1], index), Direction.DOWN) == (
        column_board(moved[::-1], index), gained)


def test_three_equal_tiles_merge_from_the_right_edge_when_moving_right():
    assert move(row_board((2, 2, 2, 0), 0), Direction.RIGHT) == (row_board((0, 0, 2, 4), 0), 4)


def test_all_lines_move_at_once_and_gains_add_up():
    cells = (
        2, 2, 0, 0,
        0, 4, 4, 0,
        8, 0, 0, 0,
        2, 4, 8, 8,
    )
    assert move(cells, Direction.LEFT) == ((
        4, 0, 0, 0,
        8, 0, 0, 0,
        8, 0, 0, 0,
        2, 4, 16, 0,
    ), 4 + 8 + 16)


@pytest.mark.parametrize("cells", [(0,) * 15, (0,) * 17, (0,) * 15 + (-1,)])
def test_invalid_board_is_an_error(cells):
    with pytest.raises(ValueError):
        move(cells, Direction.LEFT)
