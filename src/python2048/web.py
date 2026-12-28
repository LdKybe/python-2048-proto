"""ブラウザーとの接続。Pyodide の中だけで動く。

キーとボタンの操作をゲームに渡し、画面を書き換え、最高記録を localStorage に保存する。
"""

import random

import js
from pyodide.ffi import JsException, create_proxy

from python2048.game import ARROW_KEYS, Game, View
from python2048.screen import render
from python2048.store import MemoryStore

BEST_KEY = "python2048.best"


class LocalStorageStore:
    """localStorage に保存する。使えないときは、ページを開いている間だけメモリーに覚える。"""

    def __init__(self) -> None:
        self._memory = MemoryStore()

    def read(self) -> str | None:
        try:
            text = js.localStorage.getItem(BEST_KEY)
        except (JsException, AttributeError):
            return self._memory.read()
        return text if isinstance(text, str) else None  # 値がないときの null は None ではない

    def write(self, text: str) -> None:
        self._memory.write(text)
        try:
            js.localStorage.setItem(BEST_KEY, text)
        except (JsException, AttributeError):
            pass  # メモリーに覚えた値で続ける


def main(rng: random.Random | None = None) -> None:
    """新しいゲームを始めて #app に描画し、キーとボタンの操作を受け付ける。

    rng は、テストが種を固定するための引数。
    """
    app = js.document.getElementById("app")
    game = Game(rng or random.Random(), LocalStorageStore())

    def show(view: View) -> None:
        app.innerHTML = render(view)

    def on_keydown(event) -> None:
        if event.altKey or event.ctrlKey or event.metaKey:
            return  # Alt+← で戻るなど、ブラウザーの操作を妨げない
        if event.key in ARROW_KEYS:
            event.preventDefault()  # ページをスクロールさせない
            show(game.press(event.key))

    def on_click(event) -> None:
        action = event.target.getAttribute("data-action")
        if action == "new-game":
            show(game.new_game())
        elif action == "close":
            show(game.close_game_over())

    show(game.view())
    js.document.addEventListener("keydown", create_proxy(on_keydown))
    app.addEventListener("click", create_proxy(on_click))
