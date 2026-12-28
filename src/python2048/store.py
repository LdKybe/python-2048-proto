"""最高記録を読み書きするための取り決め。"""

from typing import Protocol


class BestScoreStore(Protocol):
    def read(self) -> str | None:
        """保存されている文字列。ないときは None。"""
        ...

    def write(self, text: str) -> None: ...
