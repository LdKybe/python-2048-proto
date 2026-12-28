# Research & Design Decisions

## Summary
- **Feature**: `tile-merge-puzzle`
- **Discovery Scope**: New Feature。リポジトリは新規で、既存のコード、ステアリング、現在の要件（`.kiro/baseline/`）はありません。
- **Key Findings**:
  - GitHub Pages は静的なファイルだけを配信します。Python は、遊ぶ人のブラウザーの中で動かす必要があります。
  - Pyodide（CPython を WebAssembly にしたもの、MPL-2.0）の最新の安定版は 314.0.8（2026-11-13、Python 3.14）です。npm のパッケージから必要なファイル（約 13.4 MB）を取り出して、ゲームと一緒に配信できます。
  - ゲームのルールを標準ライブラリだけの Python で書けば、同じコードを CPython の pytest でそのまま確かめられます。ルールは Lean 4.37.1 のモデルで証明し、比較テストで実際のコードと照らし合わせます。

## Research Log

### ブラウザーで Python を動かす方法
- **Context**: 要件 5.1–5.3。GitHub Pages で公開し、ゲームのルールを Python で書きます。
- **Sources Consulted**: npm レジストリ（registry.npmjs.org の `pyodide`、`@pyscript/core`、`brython`、2026-12-28 に確認）、PyPI の `pyodide-py`、`pyodide-314.0.8.tgz` の中身
- **Findings**:
  - Pyodide 314.0.8: ライセンスは MPL-2.0 です。`pyodide-py` の requires_python は `>=3.14` です。tarball には 14 個のファイルがあります: `pyodide.mjs`（約 18 KB）、`pyodide.js`、`pyodide.asm.mjs`（約 1.25 MB）、`pyodide.asm.wasm`（約 9.6 MB）、`python_stdlib.zip`（約 2.5 MB）、`pyodide-lock.json`、`package.json`、`README.md`、型定義（`pyodide.d.ts`、`ffi.d.ts`）、ソースマップ 2 つ、`console.html`、`console-v2.html`。`LICENSE` のファイルはありません（ライセンスは `package.json` の `"license": "MPL-2.0"` だけ）。標準ライブラリだけを使うなら、追加のパッケージは要りません。
  - PyScript（`@pyscript/core` 0.7.31、Apache-2.0）: Pyodide の上に乗る枠組みです。既定では Pyodide を CDN から読み込みます。この規模のゲームでは、Pyodide を直接使う場合より層が1つ増えるだけです。
  - Brython 3.15.1（BSD-3-Clause）: Python を JavaScript に変換して動かします。CPython ではないため、CPython の pytest で確かめた結果が、ブラウザーでの動きと一致する保証が弱くなります。
  - cdn.jsdelivr.net には、この環境から接続できません。registry.npmjs.org には接続できます。
- **Implications**: Pyodide を採用し、そのファイルを公開するサイトに含めます。CDN に頼らないので、公開後の動作が外部の配信元に左右されません。リポジトリには Pyodide のファイルを入れず、公開の手順の中で npm から取得します。

### Pyodide に含まれるソフトウェアのライセンス
- **Context**: npm の tarball に `LICENSE` がないため、サイトに置くライセンスの表示を決めます（実装の担当者が見つけた設計の誤りの訂正）。
- **Sources Consulted**: registry.npmjs.org の `pyodide/314.0.8`（`gitHead` は `f37a18559ae11c5f371beb1c9462a13a663fc461`）、そのコミットの `Makefile.envs`（`PYVERSION ?= 3.14.2`、`PYODIDE_VERSION ?= 314.0.8`）と `cpython/Makefile`、`pyodide-lock.json`（`python: 3.14.2`、`platform: emscripten_5_0_3`）、`pyodide.asm.wasm` の中の文字列、CPython v3.14.2 の `LICENSE` と `Doc/license.rst`。どれも raw.githubusercontent.com から取得しました。github.com のページ、www.mozilla.org、docs.python.org には、この環境から接続できません。
- **Findings**:
  - Pyodide の `LICENSE`（MPL-2.0 の全文）は、コミット `f37a18559ae11c5f371beb1c9462a13a663fc461` のソースコードにあります。
  - Pyodide の CPython のビルドには、libffi、hiwire（MPL-2.0）、XZ Utils 5.2.2 の liblzma、Zstandard 1.5.7、SQLite 3.39.0 が加わります（`cpython/Makefile`）。`pyodide.asm.wasm` には、zlib、bzip2、expat、libmpdec、SQLite、HACL* の文字列があります。
  - CPython の PSF License は、ライセンスの文書と著作権の表示を残すことを求めます。CPython に組み込まれたソフトウェア（expat、libffi、libmpdec、mimalloc、zlib など）のライセンスは、`Doc/license.rst` にまとまっています。
  - Zstandard の BSD License、Emscripten の MIT License、CPython に含まれる HACL* の MIT License（`Doc/license.rst` には載っておらず、`Modules/_hacl/` のソースの先頭に書かれている）は、配布物に表示を含めることを求めます。liblzma と SQLite はパブリックドメインです。bzip2 と zlib のライセンスは、実行できる形の配布物に表示を含める条件を持ちません。
  - Emscripten の C の標準ライブラリーは musl libc をもとにしています。Emscripten 5.0.3 の `LICENSE` は、musl libc が MIT License であることと `system/lib/libc/musl/COPYRIGHT` の場所を示すだけで、その文を含みません。そのため、`COPYRIGHT` も写します（raw.githubusercontent.com から取得できることを確かめました）。`pyodide.asm.wasm` の文字列には musl の名前は残っていませんが、C の標準ライブラリーは `pyodide.asm.wasm` に入っています（実装の担当者の指摘）。
- **Implications**: `site/pyodide-license.txt` に説明を書き、`site/licenses/` に 6 つの文書をそのまま写します（`design.md` の「ライセンスの表示」）。

### GitHub Pages への公開
- **Context**: 要件 5.1、5.2。ブリーフの前提: リポジトリの公開範囲は、ユーザーが「公開」に変更します。
- **Findings**:
  - GitHub Pages は、GitHub Actions のワークフローで作ったファイル一式（artifact）を公開できます（`actions/configure-pages`、`actions/upload-pages-artifact`、`actions/deploy-pages`）。リポジトリの設定で、Pages の公開元を「GitHub Actions」にする必要があります。
  - GitHub の API は、この環境からは使えません。アクションの最新の版は、実装のときに確かめます。
  - 既定のブランチは `main` です（`git branch -a`）。
- **Implications**: `main` への push で、テストの後にサイトを組み立てて公開するワークフローを置きます。Pages の設定とリポジトリの公開範囲の変更は、ユーザーが行う手順として `tasks.md` の `## Release` に書きます。

### Lean の準備
- **Context**: `spec.json` の `lean_target` は true です。設計の前にモデルを書き、条件を証明します。
- **Findings**:
  - elan は公式のインストーラーで `~/.elan/bin` に入ります。
  - `elan toolchain install` が使う release.lean-lang.org には、この環境から接続できません（HTTP 403）。github.com の公式のリリース（`https://github.com/leanprover/lean4/releases/download/v4.37.1/lean-4.37.1-linux.zip`）は取得できます。
  - インストールの手順: zip を取得して展開し、中のフォルダーを `~/.elan/toolchains/leanprover--lean4---v4.37.1` に移します。`lean-toolchain` が `leanprover/lean4:v4.37.1` のプロジェクトで、`~/.elan/bin/lake build` が動きます。同じネットワーク設定の別の環境（実装や検証を行う環境）でも、同じ手順で使えます。
  - モデル `lean/Models/TileMerge/` の `lake build` は、外部のパッケージなしで数秒で終わります。
- **Implications**: `lean/lean-toolchain` は `leanprover/lean4:v4.37.1` に固定します。

### 見た目
- **Context**: ブリーフの制約: 配色と画面構成は、元のゲームをまねず、このゲーム独自のものにします。元のゲームのソースコードとスタイルは複製しません。
- **Findings**: 元のゲームは、明るいベージュの背景、茶色の盤面、オレンジ系のタイル、ゲーム名とスコアを盤面の上に並べた構成で知られています。
- **Implications**: 暗い紺の背景、数字が大きくなるにつれて青緑から琥珀色、珊瑚色へと色が変わるタイル、スコアと最高記録を盤面の下に置く構成にします（`design.md` の「見た目」）。スタイルシートは一から書きます。

## Architecture Pattern Evaluation

| Option | Description | Strengths | Risks / Limitations | Notes |
|--------|-------------|-----------|---------------------|-------|
| ルール + ゲームの状態 + 描画 + ブラウザー接続 | ルール（純粋関数）、ゲームの状態（クラス）、HTML を返す描画、ブラウザーとの接続を分ける | ブラウザーなしで CPython のテストが書ける。ブラウザーに依存する部分が少ない | 描画を文字列で返すため、ブラウザーでの見た目は手で確かめる | 採用 |
| 1つのモジュールで DOM を直接操作 | Pyodide の `js` モジュールで直接書く | ファイルが少ない | CPython でテストできない | 不採用 |
| ルールだけ Python、画面は JavaScript | 画面を JavaScript で書く | ブラウザーの部品が使いやすい | Python で書く範囲が狭まり、状態が2つの言語に分かれる | 不採用 |

## Design Decisions

### Decision: Python の実行環境に Pyodide 314.0.8 を使い、サイトに含めて配信する
- **Context**: 5.1–5.3
- **Alternatives Considered**:
  1. PyScript — Pyodide の上の枠組み。既定は CDN からの読み込み
  2. Brython — Python を JavaScript に変換
  3. Pyodide を CDN から読み込む
- **Selected Approach**: 公開の手順で npm から `pyodide@314.0.8` を取得し、必要なファイルをサイトの `pyodide/` に置きます。
- **Rationale**: CPython と同じ動きなので、CPython のテストの結果がそのまま当てはまります。CDN が止まっても遊べます。
- **Trade-offs**: 最初の読み込みが約 13 MB になります。2回目からはブラウザーのキャッシュが使われます。
- **Follow-up**: 公開の後に、ブラウザーで読み込みが終わることを確かめます（Release の手順）。

### Decision: 無作為な選択に使う `random.Random` を引数で受け取り、それを呼び出す順を決めておく
- **Context**: 1.3、1.4、2.5。比較テストで、新しいタイルの位置と数字をモデルと照らし合わせます。
- **Selected Approach**: 新しいタイル1枚につき、`rng.randrange(len(空きマス))` で位置を選び、`rng.random() < 0.1` なら 4、そうでなければ 2 にします。空きマスは、上の行から順に、同じ行の中では左から順に並べます。
- **Rationale**: テストは種を固定した `random.Random` を渡すだけで、テスト用の代わりの部品を作らずに、結果を再現できます。比較テストは、置かれたマスの位置から、それが何番目の空きマスか（モデルの `k`）を逆算して、モデルの `step` と照らし合わせます。

### Decision: 最高記録はブラウザーの localStorage に、キー `python2048.best`、10進数の文字列で保存する
- **Context**: 4.3–4.5。保存の形式は、後から変えにくい決定です。
- **Selected Approach**: 値がない、数字でない、負の数のときは 0 として扱います。localStorage が使えないとき（例外）は、そのページを開いている間だけ記録を覚えておき、エラーは表示しません。
- **Trade-offs**: 別のブラウザーや機器には引き継がれません（4.5 と Boundary Context のとおり）。

### Generalization / Build vs. Adopt / Simplification
- 4方向の移動は、「1列を先頭の方向に詰めて合体させる」1つの操作の向きを変えたものとして作ります（モデルの `slideList` と同じ）。
- 作らずに採用するもの: Pyodide、GitHub Pages のアクション、Python の標準ライブラリ（`random`、`dataclasses`、`enum`）。
- 入れないもの: フレームワーク、ビルドツール、npm の依存関係（npm は Pyodide の取得だけに使います）、PyScript。

## Lean Model: 条件と受け入れ条件の照らし合わせ
| 条件 | 受け入れ条件 | 照らし合わせ |
|---|---|---|
| `sumPreserved` | 2.1, 2.2 | 受け入れ条件と同じ内容を述べている。合体は同じ数字2枚を2倍の1枚にするので、合計は変わらない。コメントは式と一致 |
| `countNotIncreasing` | 2.1, 2.2 | 受け入れ条件と同じ内容を述べている。移動だけではタイルは増えない（新しいタイルを置くのは、移動とは別の段階で、2.5 が扱う） |
| `gainZeroIffNoMerge` | 2.2, 4.2 | 受け入れ条件と同じ内容を述べている。点数は合体でできた数字の合計なので、合体がなければ 0、あれば正 |
| `atMostDouble` | 2.3 | 2.3 の一部だけを述べている（「もう一度合体しない」から導かれる上限）。2.3 そのものは比較テストで確かめる |
| `slidesToEdge` | 2.1 | 受け入れ条件と同じ内容を述べている。端かほかのタイルに当たるまで滑るので、どのタイルについても、そこから移動の方向の端までの間に空きマスは残らない |
| `overIffStuck` | 3.1, 3.2 | 受け入れ条件と同じ内容を述べている。前提「タイルが1枚以上ある」は、1.3 により常に満たされる |
| `noSpawnWhenUnchanged` | 2.6 | 受け入れ条件と同じ内容を述べている |
| `oneTileWhenChanged` | 2.5 | 受け入れ条件と同じ内容を述べている。前提「動いた後に空きがある」「v は 0 でない」を README に記載 |

## Risks & Mitigations
- 最初の読み込みが遅い（約 13 MB） — 読み込みの間は「読み込み中」と表示します。2回目からはキャッシュが効きます。
- Pyodide 314 は Python 3.14、この環境の CPython は 3.13 — 3.13 と 3.14 の両方で動く標準ライブラリの機能だけを使います。CI は 3.14 で動かします。
- アクションの版が古くなる — 実装のときに最新の版を確かめます。
- 比較テストには Lean が要る — Lean がない環境では比較テストは失敗します（飛ばしません）。CI では動かさず、実装と検証を行う環境で動かします。

## References
- https://github.com/pyodide/pyodide — Pyodide（MPL-2.0）
- https://www.npmjs.com/package/pyodide — 配布されているファイル
- https://www.npmjs.com/package/@pyscript/core — PyScript
- https://www.npmjs.com/package/brython — Brython
- https://github.com/leanprover/lean4/releases/tag/v4.37.1 — Lean 4.37.1
- https://docs.github.com/pages — GitHub Pages
