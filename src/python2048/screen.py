"""View を画面の HTML にする。"""

from html import escape

from python2048.game import View

LARGEST_COLORED = 2048  # これより大きい数字のタイルは、同じ色（vbig）にする

GAME_OVER = (
    '<div class="over" role="dialog" aria-label="ゲームオーバー">'
    '<p class="over-text">ゲームオーバー</p>'
    '<button type="button" data-action="close">閉じる</button>'
    "</div>"
)


def render(view: View) -> str:
    """#app の中身の HTML を返す。"""
    cells = "".join(_cell(value) for value in view.cells)
    over = GAME_OVER if view.game_over_shown else ""
    return (
        '<h1 class="name">python2048</h1>'
        f'<div class="field"><div class="board">{cells}</div>{over}</div>'
        '<div class="panel">'
        f'{_record("スコア", view.score)}{_record("最高記録", view.best)}'
        '<button type="button" data-action="new-game">新しいゲーム</button>'
        "</div>"
    )


def _cell(value: int) -> str:
    if value == 0:
        return '<div class="cell"></div>'
    color = f"v{value}" if value <= LARGEST_COLORED else "vbig"
    return f'<div class="tile {escape(color)}">{escape(str(value))}</div>'


def _record(label: str, value: int) -> str:
    return (
        f'<div class="record"><span class="label">{escape(label)}</span>'
        f'<span class="value">{escape(str(value))}</span></div>'
    )
