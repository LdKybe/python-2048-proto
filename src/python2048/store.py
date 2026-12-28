"""最高記録を読み書きするための取り決め。"""

from typing import Protocol


class BestScoreStore(Protocol):
    def read(self) -> str | None:
        """保存されている文字列。ないときは None。"""
        ...

    def write(self, text: str) -> None: ...


class MemoryStore:
    """メモリーだけに文字列を覚える。localStorage が使えないときと、テストで使う。"""

    def __init__(self, initial: str | None = None) -> None:
        self._text = initial

    def read(self) -> str | None:
        return self._text

    def write(self, text: str) -> None:
        self._text = text
