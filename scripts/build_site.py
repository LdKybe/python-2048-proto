"""公開するサイトを1つのフォルダーに組み立てる。

    python scripts/build_site.py --pyodide <Pyodide のフォルダー> --out <出力先>
"""

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
PACKAGE_DIR = ROOT / "src" / "python2048"

PYODIDE_FILES: tuple[str, ...] = (
    "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm",
    "python_stdlib.zip", "pyodide-lock.json",
)


def build(out_dir: Path, pyodide_dir: Path) -> list[Path]:
    """out_dir に site/ の中身、python2048/*.py と manifest.json、pyodide/ を置き、置いたファイルを返す。

    out_dir に前からあったファイルは消す。
    """
    _refuse_to_delete_sources(out_dir, pyodide_dir)
    missing = [name for name in PYODIDE_FILES if not (pyodide_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"{pyodide_dir} に Pyodide のファイルがありません: {', '.join(missing)}")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(SITE_DIR, out_dir)

    game_dir = out_dir / "python2048"
    game_dir.mkdir()
    names = sorted(path.name for path in PACKAGE_DIR.glob("*.py"))
    for name in names:
        shutil.copyfile(PACKAGE_DIR / name, game_dir / name)
    (game_dir / "manifest.json").write_text(json.dumps({"files": names}) + "\n", encoding="utf-8")

    (out_dir / "pyodide").mkdir()
    for name in PYODIDE_FILES:
        shutil.copyfile(pyodide_dir / name, out_dir / "pyodide" / name)
    return sorted(path for path in out_dir.rglob("*") if path.is_file())


def _refuse_to_delete_sources(out_dir: Path, pyodide_dir: Path) -> None:
    out = out_dir.resolve()
    for source in (SITE_DIR, PACKAGE_DIR, pyodide_dir.resolve()):
        if source.is_relative_to(out):
            raise ValueError(f"出力先 {out_dir} は、サイトの材料のフォルダー {source} を含んでいます")


def main() -> None:
    parser = argparse.ArgumentParser(description="公開するサイトを組み立てる")
    parser.add_argument("--pyodide", type=Path, required=True, help="Pyodide のファイルがあるフォルダー")
    parser.add_argument("--out", type=Path, required=True, help="出力先。前からあったファイルは消す")
    args = parser.parse_args()
    files = build(args.out, args.pyodide)
    print(f"{args.out} に {len(files)} 個のファイルを置きました。")


if __name__ == "__main__":
    main()
