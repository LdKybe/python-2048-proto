"""Lean のモデル TileMerge の確認を1つのコマンドで行う。

    python scripts/lean_check.py

次をすべて満たせば終了コード 0、1つでも満たさなければ 1 で終わる。
- lean/ の `lake build` が成功する
- 定義、条件、証明のファイルに禁止された語がない
- 条件ごとに、その条件そのものの証明 `<name>_proved` がある
- 証明が使う公理が、許されたものだけである
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

LEAN_DIR = Path(__file__).resolve().parent.parent / "lean"
MODEL = "TileMerge"
FORBIDDEN = ("sorry", "axiom", "native_decide", "unsafe", "partial")
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def find_lake() -> str | None:
    found = shutil.which("lake")
    if found:
        return found
    elan = Path.home() / ".elan" / "bin" / "lake"
    return str(elan) if elan.exists() else None


def forbidden_words(model_dir: Path) -> list[str]:
    pattern = re.compile(rf"\b({'|'.join(FORBIDDEN)})\b")
    problems = []
    for name in ("Defs.lean", "Statements.lean", "Proofs.lean"):
        lines = (model_dir / name).read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            for word in pattern.findall(line):
                problems.append(f"{name}:{number}: 禁止された語 {word}")
    return problems


def conditions(model_dir: Path) -> list[str]:
    text = (model_dir / "Statements.lean").read_text(encoding="utf-8")
    return re.findall(r"^def\s+(\w+)\s*:\s*Prop\s*:=", text, re.MULTILINE)


def print_axioms(lake: str, names: list[str]) -> subprocess.CompletedProcess[str]:
    """証明が条件そのものの証明であることを Lean に確かめさせ、使う公理を表示させる。"""
    lines = [f"import Models.{MODEL}.Proofs", f"open {MODEL}"]
    for name in names:
        lines.append(f"example : {name} := {name}_proved")
        lines.append(f"#print axioms {name}_proved")
    return subprocess.run(
        [lake, "env", "lean", "--stdin"],
        cwd=LEAN_DIR, input="\n".join(lines) + "\n",
        capture_output=True, text=True, encoding="utf-8",
    )


def axioms_used(output: str, name: str) -> set[str] | None:
    """`#print axioms` の出力から、証明が使う公理を読む。出力にないときは None。"""
    found = re.search(
        rf"'(?:{MODEL}\.)?{name}_proved' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])",
        output,
    )
    if found is None:
        return None
    return {axiom.strip() for axiom in (found[2] or "").split(",") if axiom.strip()}


def main() -> int:
    lake = find_lake()
    if lake is None:
        print("NG: lake がありません。README.md の手順で Lean 4.37.1 をインストールしてください。")
        return 1
    if subprocess.run([lake, "build"], cwd=LEAN_DIR).returncode != 0:
        print("NG: lake build が失敗しました。")
        return 1

    model_dir = LEAN_DIR / "Models" / MODEL
    problems = forbidden_words(model_dir)
    names = conditions(model_dir)
    if not names:
        problems.append("Statements.lean に条件がありません")

    result = print_axioms(lake, names)
    if result.returncode != 0:
        problems.append(f"証明の確認が失敗しました:\n{result.stdout}{result.stderr}")

    print(f"条件 {len(names)} 件:")
    for name in names:
        used = axioms_used(result.stdout, name)
        if used is None:
            problems.append(f"{name}: 証明 {name}_proved がありません")
            print(f"  {name}: 証明なし")
            continue
        print(f"  {name}: {', '.join(sorted(used)) or '公理なし'}")
        if not used <= ALLOWED_AXIOMS:
            problems.append(f"{name}: 許されていない公理 {', '.join(sorted(used - ALLOWED_AXIOMS))}")

    for problem in problems:
        print(f"NG: {problem}")
    if problems:
        return 1
    print("OK: Lean の確認を通りました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
