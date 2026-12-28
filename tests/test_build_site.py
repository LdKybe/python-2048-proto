"""公開するサイトの組み立て（build_site.build と、そのコマンド build_site.main）。"""

import json
import os
import re
import subprocess
import sys

import pytest

from scripts.build_site import ROOT, build, main

PYTHON_FILES = ["__init__.py", "game.py", "rules.py", "screen.py", "store.py", "web.py"]
PYODIDE_FILES = [
    "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json",
]
LICENSES = [
    "python-LICENSE.txt", "python-incorporated-software.rst", "zstd-LICENSE.txt",
    "emscripten-LICENSE.txt", "musl-COPYRIGHT.txt", "hacl-LICENSE.txt",
]


SITE_FILE_COUNT = 5 + len(LICENSES) + len(PYTHON_FILES) + len(PYODIDE_FILES)


@pytest.fixture
def pyodide(tmp_path):
    """Pyodide のファイルの代わりを置いたフォルダー。"""
    folder = tmp_path / "package"
    folder.mkdir()
    for name in (*PYODIDE_FILES, "console.html"):
        (folder / name).write_bytes(name.encode())
    return folder


@pytest.mark.boundary
def test_site_holds_page_game_and_pyodide_and_nothing_old(tmp_path, pyodide):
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


# コマンド


def files_in(folder):
    return [path for path in folder.rglob("*") if path.is_file()]


@pytest.mark.boundary
def test_command_builds_the_site_and_reports_the_number_of_files(
        tmp_path, pyodide, monkeypatch, capsys):
    out = tmp_path / "_site"
    monkeypatch.setattr(sys, "argv", ["build_site.py", "--pyodide", str(pyodide), "--out", str(out)])
    main()
    assert len(files_in(out)) == SITE_FILE_COUNT
    assert capsys.readouterr().out == f"{out} に {SITE_FILE_COUNT} 個のファイルを置きました。\n"


@pytest.mark.parametrize("given, missing", [("--out", "--pyodide"), ("--pyodide", "--out")])
def test_command_names_the_missing_argument_and_writes_nothing(
        tmp_path, monkeypatch, capsys, given, missing):
    folder = tmp_path / "folder"
    monkeypatch.setattr(sys, "argv", ["build_site.py", given, str(folder)])
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 2
    # 使い方の行には両方の引数が出るので、最後の行で確かめる。
    message = capsys.readouterr().err.splitlines()[-1]
    assert missing in message and given not in message
    assert not list(tmp_path.iterdir())


@pytest.mark.boundary
def test_command_runs_as_a_process(tmp_path, pyodide):
    out = tmp_path / "_site"
    result = subprocess.run(
        [sys.executable, "scripts/build_site.py", "--pyodide", str(pyodide), "--out", str(out)],
        cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True, text=True, encoding="utf-8",
    )
    assert (result.returncode, result.stderr) == (0, "")
    assert result.stdout == f"{out} に {SITE_FILE_COUNT} 個のファイルを置きました。\n"
    assert len(files_in(out)) == SITE_FILE_COUNT
