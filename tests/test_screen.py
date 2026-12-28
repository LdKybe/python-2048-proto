"""画面の内容（screen.render）。"""

from html.parser import HTMLParser

import pytest

from python2048.game import View
from python2048.screen import render

CELLS = (
    2, 4, 8, 16,
    32, 64, 128, 256,
    512, 1024, 2048, 4096,
    0, 0, 0, 2,
)
FULL = (2, 4, 2, 4, 4, 2, 4, 2) * 2


def view(cells=CELLS, score=356, best=1200, game_over=False, game_over_shown=False):
    return View(cells, score, best, game_over, game_over_shown)


PLAYING = view()
OVER_SHOWN = view(cells=FULL, game_over=True, game_over_shown=True)
OVER_CLOSED = view(cells=FULL, game_over=True)


class Page(HTMLParser):
    """描画した HTML から、見える文字、ボタン、マスを読み取る。"""

    def __init__(self, html):
        super().__init__()
        self.texts = []
        self.buttons = {}
        self.cells = []
        self._classes = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self._classes = (attrs.get("class") or "").split()
        if tag == "button":
            self.buttons[attrs.get("data-action")] = attrs
        if "cell" in self._classes or "tile" in self._classes:
            self.cells.append((self._classes, ""))

    def handle_data(self, data):
        if text := data.strip():
            self.texts.append(text)
            if "tile" in self._classes:
                self.cells[-1] = (self._classes, text)


def numbers(cells):
    return [str(value) for value in cells if value]


def test_playing_screen_shows_only_name_board_scores_and_button():
    # 見える文字のすべて。2048 のタイルがあっても、達成の知らせも、目的の説明もない。
    assert Page(render(PLAYING)).texts == [
        "python2048", *numbers(CELLS), "スコア", "356", "最高記録", "1200", "新しいゲーム",
    ]


def test_board_has_sixteen_cells_with_a_class_per_number():
    cells = Page(render(PLAYING)).cells
    assert [text for _, text in cells] == [str(value) if value else "" for value in CELLS]
    assert [classes for classes, _ in cells] == [
        ["tile", "v2"], ["tile", "v4"], ["tile", "v8"], ["tile", "v16"],
        ["tile", "v32"], ["tile", "v64"], ["tile", "v128"], ["tile", "v256"],
        ["tile", "v512"], ["tile", "v1024"], ["tile", "v2048"], ["tile", "vbig"],
        ["cell"], ["cell"], ["cell"], ["tile", "v2"],
    ]


def test_game_over_is_shown_over_the_board_with_a_close_button():
    page = Page(render(OVER_SHOWN))
    assert page.texts == [
        "python2048", *numbers(FULL), "ゲームオーバー", "閉じる",
        "スコア", "356", "最高記録", "1200", "新しいゲーム",
    ]
    assert "close" in page.buttons and "disabled" not in page.buttons["close"]


def test_closed_game_over_leaves_the_board_visible():
    page = Page(render(OVER_CLOSED))
    assert "ゲームオーバー" not in render(OVER_CLOSED)
    assert "close" not in page.buttons
    assert [text for _, text in page.cells] == numbers(FULL)


@pytest.mark.parametrize("shown", [PLAYING, OVER_SHOWN, OVER_CLOSED])
def test_new_game_button_can_always_be_pressed(shown):
    buttons = Page(render(shown)).buttons
    assert "new-game" in buttons and "disabled" not in buttons["new-game"]
