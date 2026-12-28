"""比較テスト用: Lean のモデル TileMerge の実行ファイルに問い合わせる。

問い合わせの形式は lean/Models/TileMerge/README.md。
"""

import subprocess
from collections.abc import Sequence
from pathlib import Path

EXECUTABLE = (
    Path(__file__).resolve().parent.parent
    / "lean" / ".lake" / "build" / "bin" / "tilemerge-oracle"
)

Cells = tuple[int, ...]


class Oracle:
    """モデルの実行ファイルを1つ起動し、1行ずつ問い合わせる。with で使うと、最後に止める。"""

    def __init__(self) -> None:
        if not EXECUTABLE.exists():
            raise FileNotFoundError(
                f"{EXECUTABLE} がありません。先に python scripts/lean_check.py を実行してください。"
            )
        self._process = subprocess.Popen(
            [str(EXECUTABLE)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
        )

    def __enter__(self) -> "Oracle":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        # 標準入力を閉じると、実行ファイルは自分で終わる。
        self._process.communicate()

    def move(self, direction: str, cells: Sequence[int]) -> tuple[Cells, int]:
        """方向 (L, R, U, D) に動かした後の盤面と、加わる点数。"""
        return self._board(f"move {direction} {_join(cells)}")

    def step(self, direction: str, k: int, v: int, cells: Sequence[int]) -> tuple[Cells, int]:
        """動かした後、k 番目の空きマスに v のタイルを置いた盤面と、加わる点数。"""
        return self._board(f"step {direction} {k} {v} {_join(cells)}")

    def over(self, cells: Sequence[int]) -> bool:
        answer = self._ask(f"over {_join(cells)}")
        if answer not in ("true", "false"):
            raise ValueError(f"モデルの答えが読めません: {answer!r}")
        return answer == "true"

    def _board(self, line: str) -> tuple[Cells, int]:
        numbers = [int(word) for word in self._ask(line).split()]
        if len(numbers) != 17:
            raise ValueError(f"モデルの答えが読めません: {numbers}（問い合わせ: {line}）")
        return tuple(numbers[:16]), numbers[16]

    def _ask(self, line: str) -> str:
        self._process.stdin.write(line + "\n")
        self._process.stdin.flush()
        answer = self._process.stdout.readline().strip()
        if answer in ("", "error"):
            raise ValueError(f"モデルが答えられません: {answer!r}（問い合わせ: {line}）")
        return answer


def _join(cells: Sequence[int]) -> str:
    return " ".join(str(cell) for cell in cells)
