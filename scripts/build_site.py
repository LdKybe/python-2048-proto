"""公開するサイトを1つのフォルダーに組み立てる。"""

from pathlib import Path


def build(out_dir: Path, pyodide_dir: Path) -> list[Path]:
    """out_dir にサイトのファイルを置き、置いたファイルを返す。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    marker = out_dir / "SKELETON.txt"
    marker.write_text("SKELETON\n", encoding="utf-8")
    return [marker]
