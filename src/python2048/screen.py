"""View を画面の HTML にする。"""

from python2048.game import View


def render(view: View) -> str:
    """#app の中身の HTML を返す。"""
    return "<p>SKELETON python2048</p>"
