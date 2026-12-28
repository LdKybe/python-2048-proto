# python2048

ブラウザーで遊べる、タイルを合体させるパズルゲームです。ルールと画面の内容は Python で書かれていて、[Pyodide](https://pyodide.org/) を使ってブラウザーの中で動きます。

## 遊び方

- 矢印キーを押すと、すべてのタイルがその方向に滑ります。同じ数字のタイルがぶつかると、2倍の数字の1枚に合体し、その数字がスコアに加わります。
- 盤面が変わるたびに、空いているマスの1つに新しいタイル（2 か 4）が置かれます。
- 空いているマスも、隣り合う同じ数字もなくなると、ゲームオーバーです。「閉じる」で表示を消すと、最後の盤面を見られます。
- 「新しいゲーム」で、いつでも始め直せます。
- 最高記録は、遊んだブラウザーに保存されます。

キーボードのない機器では操作できません。

## 手元で動かす

Python 3.13 以上と、npm が必要です。

```bash
npm pack pyodide@314.0.8
tar -xzf pyodide-314.0.8.tgz
python scripts/build_site.py --pyodide package --out _site
python -m http.server --directory _site 8000
```

ブラウザーで http://localhost:8000/ を開きます。`_site` にあったファイルは、組み立てのたびに消えます。

## テスト

```bash
pip install "pytest>=9"
python -m pytest --ignore=tests/test_lean_compare.py
```

`tests/test_lean_compare.py` は、ゲームのルールを Lean のモデルと比べます。次の「Lean の確認」の後に、すべてのテストを動かせます。

```bash
python -m pytest
```

### ブラウザーのテスト

ゲームの読み込み（`site/main.js`）は、組み立てたサイトを本物のブラウザーで開いて確かめます。Node.js 22 以上と、「手元で動かす」で展開した Pyodide（`package/`）が必要です。

```bash
npm ci
npx playwright install chromium
npm run test:browser
```

- インストール済みの Chrome を使うときは、`npx playwright install` の代わりに、環境変数 `CHROME_PATH` に実行ファイルのパスを入れます。
- Pyodide が `package/` 以外にあるときは、環境変数 `PYODIDE_DIR` にフォルダーの絶対パスを入れます。

### 変異テスト

`site/main.js` を少しずつ書き換え、ブラウザーのテストが失敗するかを確かめます。時間がかかるので、公開のときには動かしません。

```bash
npm run test:mutation
```

レポートは `reports/mutation/mutation.html` にできます。

## Lean の確認

ルールのモデルと、その証明が `lean/` にあります。Lean 4.37.1 が必要です（[elan](https://github.com/leanprover/elan) でインストールします。約 3 GB）。

```bash
python scripts/lean_check.py
```

`release.lean-lang.org` に接続できない環境でのインストールの方法と、モデルの説明は [lean/Models/TileMerge/README.md](lean/Models/TileMerge/README.md) にあります。

## 公開

`main` に push すると、`.github/workflows/pages.yml` がテスト、組み立て、ブラウザーのテスト、GitHub Pages への公開を行います。GitHub の Actions の画面から、手動でも実行できます。

最初に1回だけ、GitHub でリポジトリの設定が必要です。

1. Settings → General → Danger Zone で、リポジトリの公開範囲を「Public」にする。
2. Settings → Pages の「Build and deployment」で、Source を「GitHub Actions」にする。

## ライセンスの表示

公開するサイトには Pyodide が含まれます。そのライセンスとソースコードの入手先は [site/pyodide-license.txt](site/pyodide-license.txt) にあります。
