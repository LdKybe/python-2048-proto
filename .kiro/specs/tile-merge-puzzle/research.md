# Research & Design Decisions

> 調査の途中です。設計（`design.md`）はまだ書いていません。Lean を使えるかどうかの回答を待っています（下の「Lean の準備」）。

## Summary
- **Feature**: `tile-merge-puzzle`
- **Discovery Scope**: New Feature（新しいリポジトリ。既存のコード、ステアリング、現在の要件はありません）
- **Key Findings**:
  - GitHub Pages は静的なファイルだけを配信します。Python は、遊ぶ人のブラウザーの中で動かす必要があります。
  - Pyodide（CPython を WebAssembly にしたもの、MPL-2.0）の最新の安定版は 314.0.8（2026-11-13、Python 3.14）です。npm のパッケージは約 13.9 MB で、静的なファイルとしてリポジトリに置けます。
  - Lean のツールチェーンを配布している release.lean-lang.org に、この環境からは接続できません。

## Research Log

### ブラウザーで Python を動かす方法
- **Context**: 要件 5.1–5.3。GitHub Pages で公開し、ゲームのルールを Python で書きます。
- **Sources Consulted**: npm レジストリ（registry.npmjs.org の `pyodide`、`@pyscript/core`、`brython`、2026-12-28 に確認）、PyPI の `pyodide-py`
- **Findings**:
  - Pyodide 314.0.8: ライセンスは MPL-2.0 です。`pyodide-py` の requires_python は `>=3.14` です。npm の tarball には `pyodide.js`、`pyodide.mjs`、`pyodide.asm.mjs`（約 1.25 MB）、`pyodide.asm.wasm`（約 9.6 MB）、`python_stdlib.zip`（約 2.5 MB）、`pyodide-lock.json` が入っています。標準ライブラリだけを使うなら、追加のパッケージは要りません。
  - PyScript（`@pyscript/core` 0.7.31、Apache-2.0）: Pyodide の上に乗る枠組みです。既定では Pyodide を CDN から読み込みます。
  - Brython 3.15.1（BSD-3-Clause）: Python を JavaScript に変換して動かします。CPython ではないため、同じコードを CPython の pytest で確かめても、ブラウザーでの動きと一致する保証が弱くなります。
  - cdn.jsdelivr.net には、この環境から接続できません。registry.npmjs.org には接続できます。
- **Implications**: Pyodide のファイルをリポジトリに置き、GitHub Pages から一緒に配信する案が有力です。CDN に頼らないので、公開後の動作が外部の配信元に左右されません。ゲームのルールは標準ライブラリだけの Python で書けば、同じコードを CPython の pytest でそのまま確かめられます。

### Lean の準備
- **Context**: `spec.json` の `lean_target` は true です（盤面と移動の方向から、次の盤面とスコアを決めるルール）。設計の前にモデルを書き、条件を証明する必要があります。
- **Findings**:
  - elan 自体はインストールできました（`~/.elan/bin`）。
  - `elan toolchain install stable` は失敗しました。ツールチェーンを配布している release.lean-lang.org への接続が、この環境のネットワーク設定で拒否されます（HTTP 403）。
  - ツールチェーンのインストールには数分かかり、約 3 GB を使います。ディスクの空きは約 60 GB です。
- **Implications**: Lean を使えるようにするか、この仕様では Lean を使わないかを、ユーザーに決めてもらう必要があります。決まるまで設計は書きません。

## References
- https://github.com/pyodide/pyodide — Pyodide（MPL-2.0）
- https://www.npmjs.com/package/pyodide — 配布されているファイル
- https://www.npmjs.com/package/@pyscript/core — PyScript
- https://www.npmjs.com/package/brython — Brython
