"""公開するサイトの組み立て（build_site.build）。"""

import json
import re

import pytest

from scripts.build_site import ROOT, build

PYTHON_FILES = ["__init__.py", "game.py", "rules.py", "screen.py", "store.py", "web.py"]
PYODIDE_FILES = [
    "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json",
]
LICENSES = [
    "python-LICENSE.txt", "python-incorporated-software.rst", "zstd-LICENSE.txt",
    "emscripten-LICENSE.txt", "musl-COPYRIGHT.txt", "hacl-LICENSE.txt",
]


@pytest.mark.boundary
def test_site_holds_page_game_and_pyodide_and_nothing_old(tmp_path):
    pyodide = tmp_path / "package"
    pyodide.mkdir()
    for name in (*PYODIDE_FILES, "console.html"):
        (pyodide / name).write_bytes(name.encode())
    out = tmp_path / "_site"
    build(out, pyodide)
    (out / "old").mkdir()
    (out / "old" / "page.html").write_text("old")

    written = build(out, pyodide)

    expected = {
        "index.html", "main.js", "style.css",
        "pyodide-license.txt", *(f"licenses/{name}" for name in LICENSES),
        *(f"python2048/{name}" for name in PYTHON_FILES), "python2048/manifest.json",
        *(f"pyodide/{name}" for name in PYODIDE_FILES),
    }
    in_folder = {path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()}
    assert in_folder == expected
    assert {path.relative_to(out).as_posix() for path in written} == expected
    assert json.loads((out / "python2048/manifest.json").read_text("utf-8")) == {
        "files": PYTHON_FILES}
    # ライセンスへのリンクは、ゲームが書き換える #app の外の、後ろにある。
    after_app = (out / "index.html").read_text("utf-8").partition("</main>")[2]
    links = re.findall(r'<a href="([^"]*)">([^<]*)</a>', after_app)
    assert links == [("pyodide-license.txt", "ライセンス")]
    assert (out / "pyodide/pyodide.mjs").read_bytes() == b"pyodide.mjs"
    assert "def move(" in (out / "python2048/rules.py").read_text("utf-8")


def test_missing_pyodide_files_are_named(tmp_path):
    with pytest.raises(FileNotFoundError) as error:
        build(tmp_path / "_site", tmp_path)
    for name in PYODIDE_FILES:
        assert name in str(error.value)
    assert not (tmp_path / "_site").exists()


def test_only_the_missing_pyodide_file_is_named(tmp_path):
    for name in PYODIDE_FILES[1:]:
        (tmp_path / name).touch()
    with pytest.raises(FileNotFoundError) as error:
        build(tmp_path / "_site", tmp_path)
    assert PYODIDE_FILES[0] in str(error.value)
    assert PYODIDE_FILES[1] not in str(error.value)


@pytest.mark.parametrize("source", ["site", "src/python2048", "."])
def test_a_folder_that_holds_the_sources_is_refused(tmp_path, source):
    # 出力先の前のファイルは消すので、材料の入ったフォルダーは出力先にできない。
    # Pyodide のファイルがないので、断らない場合も、何も消さずに FileNotFoundError になる。
    with pytest.raises(ValueError):
        build(ROOT / source, tmp_path)


def test_the_pyodide_folder_is_refused(tmp_path):
    with pytest.raises(ValueError):
        build(tmp_path, tmp_path / "package")
