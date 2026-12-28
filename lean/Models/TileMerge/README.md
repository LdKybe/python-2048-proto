# TileMerge: python2048 のルールのモデル

仕様 `tile-merge-puzzle` のルール（盤面と移動の方向から、次の盤面と加わる点数を決めるルール）を Lean 4 で書き、守るべき条件を証明したものです。

## ファイル
| File | Content |
|---|---|
| `Defs.lean` | 盤面（4×4、空きは 0）、1列の合体（`mergeLine`）、滑らせる操作（`slideList`）、4方向の移動（`move`）、ゲームオーバー（`gameOver`）、新しいタイルを置く1手（`step`） |
| `Statements.lean` | 条件 8 つ（`sumPreserved`、`countNotIncreasing`、`gainZeroIffNoMerge`、`atMostDouble`、`slidesToEdge`、`overIffStuck`、`noSpawnWhenUnchanged`、`oneTileWhenChanged`） |
| `Proofs.lean` | 各条件の証明（`<name>_proved`） |
| `Oracle.lean` | 比較テスト用の実行ファイル `tilemerge-oracle` |

## モデルが扱わないこと（前提）
- 無作為な選択: どの空きマスに置くかと、2 か 4 か。`step` は、空きマスの一覧の何番目か（`k`）と数字（`v`）を外から受け取ります。90% と 10% の確率（1.4）と、開始時の2枚（1.3）は、Python のテストで確かめます。
- スコアの累計、最高記録、画面の表示、キーの種類。
- `overIffStuck` は、タイルが1枚以上ある盤面についての条件です。ゲーム中の盤面には、いつもタイルがあります（1.3）。
- `oneTileWhenChanged` は、動いた後の盤面に空きがあり、`v` が 0 でない場合の条件です。

## 実行
```
cd lean
lake build                                   # モデル、証明、実行ファイルを作る
.lake/build/bin/tilemerge-oracle < input.txt # 1行に1つの問い合わせ
```
問い合わせの形式（数は空白で区切る。盤面は上の行から、左から順に 16 個、空きは 0）:
- `move <L|R|U|D> <盤面>` → 動いた後の盤面 16 個と、加わる点数
- `step <L|R|U|D> <k> <v> <盤面>` → 新しいタイルを置いた後の盤面 16 個と、加わる点数
- `over <盤面>` → `true` または `false`
- 形式が違う行には `error` と答えます。

Lean 4.37.1 のインストール: `release.lean-lang.org` に接続できない環境では、
`https://github.com/leanprover/lean4/releases/download/v4.37.1/lean-4.37.1-linux.zip` を展開し、
中のフォルダーを `~/.elan/toolchains/leanprover--lean4---v4.37.1` に置きます（elan は別にインストール）。

## 証明のない条件
- なし（8 つすべてに証明があります）。
