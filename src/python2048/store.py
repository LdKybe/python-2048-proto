"""最高記録を読み書きするための取り決めと、保存された文字列の読み方。"""

from typing import Protocol


class BestScoreStore(Protocol):
    def read(self) -> str | None:
        """保存されている文字列。ないときは None。"""
        ...

    def write(self, text: str) -> None: ...


def parse_best(text: str | None) -> int:
    """10進数の 0 以上の整数ならその値、それ以外は 0。"""
    if text is None or not (text.isascii() and text.isdigit()):
        return 0
    try:
        return int(text)
    except ValueError:  # 桁が多すぎて int が受け付けない
        return 0


class MemoryStore:
    """メモリーだけに文字列を覚える。localStorage が使えないときと、テストで使う。"""

    def __init__(self, initial: str | None = None) -> None:
        self._text = initial

    def read(self) -> str | None:
        return self._text

    def write(self, text: str) -> None:
        self._text = text
