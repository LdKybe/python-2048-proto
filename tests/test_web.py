"""ブラウザーとの接続（web.main）。ページは、Python から使う部分だけの代わりで動かす。"""

import importlib
import random
import re
import sys
from types import ModuleType, SimpleNamespace

import pytest

from python2048.screen import render
from python2048.store import MemoryStore

ARROWS = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"]
BEST_KEY = "python2048.best"
JS_NULL = object()  # Pyodide では、JavaScript の null は None ではない


class JsException(Exception):
    """pyodide.ffi.JsException の代わり。"""


class Proxy:
    """pyodide.ffi.create_proxy が返すものの代わり。"""

    def __init__(self, function):
        self.call = function


class Target:
    """イベントを受け付けるもの（document と #app）。"""

    def __init__(self):
        self._listeners = {}

    def addEventListener(self, kind, listener):
        assert isinstance(listener, Proxy), "create_proxy を通していない関数は、後で呼べない"
        self._listeners.setdefault(kind, []).append(listener)

    def send(self, kind, event):
        for listener in self._listeners.get(kind, []):
            listener.call(event)


class Storage:
    """localStorage の代わり。error があるときは、読み書きのたびにそれを投げる。"""

    def __init__(self, items=(), error=None):
        self.items = dict(items)
        self.writes = []
        self._error = error

    def getItem(self, key):
        self._fail()
        return self.items.get(key, JS_NULL)

    def setItem(self, key, text):
        self._fail()
        self.writes.append((key, text))
        self.items[key] = text

    def _fail(self):
        if self._error is not None:
            raise self._error


class Page:
    """web.main を動かしたページ。"""

    def __init__(self):
        self.app = Target()
        self.app.innerHTML = "読み込み中…"
        self.document = Target()
        self.document.getElementById = {"app": self.app}.get

    @property
    def html(self):
        return self.app.innerHTML

    @property
    def tiles(self):
        return re.findall(r'<div class="tile [^"]*">(\d+)</div>', self.html)

    @property
    def score_and_best(self):
        return tuple(int(text) for text in re.findall(r'<span class="value">(\d+)</span>', self.html))

    def press(self, key, **modifiers):
        """キーを押し、preventDefault が呼ばれた回数を返す。"""
        prevented = []
        held = {"altKey": False, "ctrlKey": False, "metaKey": False} | modifiers
        self.document.send("keydown", SimpleNamespace(
            key=key, preventDefault=lambda: prevented.append(key), **held))
        return len(prevented)

    def click(self, action):
        """data-action が action の要素をクリックする。JS_NULL は、data-action のない要素。"""
        target = SimpleNamespace(getAttribute={"data-action": action}.get)
        self.app.send("click", SimpleNamespace(target=target))


@pytest.fixture
def open_page(monkeypatch):
    """ページを開いて web.main を動かす関数。storage が None のページには、localStorage がない。"""

    def open_(storage, **arguments):
        page = Page()
        js = ModuleType("js")
        js.document = page.document
        if storage is not None:
            js.localStorage = storage
        ffi = ModuleType("pyodide.ffi")
        ffi.create_proxy, ffi.JsException = Proxy, JsException
        pyodide = ModuleType("pyodide")
        pyodide.ffi = ffi
        for name, module in {"js": js, "pyodide": pyodide, "pyodide.ffi": ffi}.items():
            monkeypatch.setitem(sys.modules, name, module)
        monkeypatch.delitem(sys.modules, "python2048.web", raising=False)
        importlib.import_module("python2048.web").main(**arguments)
        return page

    yield open_
    sys.modules.pop("python2048.web", None)  # 代わりを import したままの web を、後に残さない


@pytest.fixture
def seeded(open_page, new_seeded_game):
    """同じ種で始めたページと、それに並べて動かすゲーム。"""

    def create(storage=None, best=None):
        page = open_page(Storage() if storage is None else storage, rng=random.Random(0))
        return page, new_seeded_game(0, MemoryStore(best))

    return create


def play_to_the_end(page, game):
    """ゲームオーバーまで矢印キーを押す。1回ごとに、画面がゲームのとおりで、既定の動作が止まる。"""
    keys = random.Random(0)
    for _ in range(2000):
        key = keys.choice(ARROWS)
        view = game.press(key)
        assert page.press(key) == 1
        assert page.html == render(view)
        if view.game_over:
            return
    pytest.fail("ゲームオーバーにならない")


# 開始


def test_page_opens_with_a_new_game(open_page):
    page = open_page(Storage())
    assert "python2048" in page.html
    assert len(page.tiles) == 2
    assert page.score_and_best == (0, 0)


@pytest.mark.parametrize("saved, best", [
    ({BEST_KEY: "1200"}, 1200),
    ({BEST_KEY: "abc"}, 0),
    ({"other": "1200"}, 0),
])
def test_page_opens_with_the_saved_best_score(open_page, saved, best):
    assert open_page(Storage(saved)).score_and_best == (0, best)


# 操作


@pytest.mark.parametrize("key", ARROWS)
def test_arrow_key_moves_the_board_and_does_not_scroll(seeded, key):
    page, game = seeded()
    before = page.html
    assert page.press(key) == 1
    assert page.html == render(game.press(key)) != before


@pytest.mark.parametrize("key, modifiers", [
    ("a", {}),
    ("Enter", {}),
    *((key, {held: True}) for key in ARROWS for held in ("altKey", "ctrlKey", "metaKey")),
])
def test_other_keys_and_browser_shortcuts_are_left_to_the_browser(seeded, key, modifiers):
    page, _ = seeded()
    before = page.html
    assert page.press(key, **modifiers) == 0
    assert page.html == before


def test_buttons_close_the_message_and_start_a_new_game(seeded):
    page, game = seeded()
    play_to_the_end(page, game)
    over = page.html
    assert "ゲームオーバー" in over

    page.click(JS_NULL)
    assert page.html == over

    page.click("close")
    assert page.html == render(game.close_game_over())
    assert "ゲームオーバー" not in page.html

    page.click("new-game")
    assert page.html == render(game.new_game())
    assert len(page.tiles) == 2


# 最高記録


def test_best_score_is_saved_only_when_the_score_exceeds_it(seeded):
    storage = Storage({BEST_KEY: "100"})
    page, game = seeded(storage, best="100")
    play_to_the_end(page, game)
    score, best = page.score_and_best
    assert score == best > 100
    saved = [int(text) for _, text in storage.writes]
    assert {key for key, _ in storage.writes} == {BEST_KEY}
    assert saved == sorted(set(saved)) and saved[0] > 100
    assert storage.items[BEST_KEY] == str(best)


@pytest.mark.parametrize("storage", [Storage(error=JsException("SecurityError")), None])
def test_game_goes_on_when_the_storage_cannot_be_used(open_page, new_seeded_game, storage):
    page = open_page(storage, rng=random.Random(0))
    play_to_the_end(page, new_seeded_game(0))
    score, best = page.score_and_best
    assert score == best > 0
