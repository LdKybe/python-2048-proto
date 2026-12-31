# python2048

## Overview
python2048 は、4×4 の盤面のタイルを矢印キーで動かし、同じ数字のタイルを合体させるパズルゲームです。ページを開くとすぐに始まり、スコアと最高記録を表示します。2048 のタイルを作ることは目的にせず、動かせるタイルがある間は続きます。

ゲームのルールと画面の内容は Python で書き、Pyodide（CPython を WebAssembly にしたもの）でブラウザーの中で動かします。サーバーは使わず、GitHub Pages で静的なサイトとして公開します。

## Boundary

### Owns
- ゲームのルール: 移動、合体、点数、ゲームオーバーの判定
- 1 回のゲームの状態: 盤面、スコア、最高記録、「ゲームオーバー」の表示の有無、新しいタイルの無作為な選択
- 画面の内容と見た目
- ブラウザーとの接続: キーとボタンの受け取り、画面の書き換え、最高記録の保存
- 保存の形式: localStorage のキー `python2048.best`、10 進数の文字列
- 公開するサイトの組み立て、同梱するソフトウェアのライセンスの表示、公開のワークフロー
- Lean のモデル `TileMerge` と、実際のコードとの比較テスト

### Does Not Own
- リポジトリの公開範囲と、GitHub Pages の設定（ユーザーが GitHub の画面で行う）
- Pyodide そのもの（npm から取得し、手を加えない）
- キーボードのない機器での操作
- 盤面の保存と、別のブラウザーや機器への最高記録の引き継ぎ

## Structure

| Part | Files | Role |
|---|---|---|
| Rules | `src/python2048/rules.py` | 盤面と方向から、次の盤面と点数を決める純粋関数。盤面は長さ 16 の `tuple[int, ...]`（上の行から順に、同じ行の中では左から順。空きは 0） |
| Game | `src/python2048/game.py` | 1 回のゲームの状態。操作を受けて `View` を返す。乱数と保存先は引数で受け取る |
| Store | `src/python2048/store.py` | 最高記録を読み書きするための取り決め（インターフェース）、保存された文字列の読み方、メモリーだけの保存先 |
| Screen | `src/python2048/screen.py`、`site/style.css` | `render(view)` が `#app` の中身の HTML を文字列で返す |
| Web | `src/python2048/web.py`、`site/main.js`、`site/index.html` | Pyodide の読み込み、キーとボタンの受け取り、画面の書き換え、localStorage。`index.html` の一番下（`#app` の外）にライセンスへのリンク |
| BuildSite | `scripts/build_site.py`、`site/pyodide-license.txt`、`site/licenses/` | 公開するファイル一式を 1 つのフォルダーに組み立てる |
| Workflow | `.github/workflows/pages.yml` | `main` への push で、pytest、組み立て、ブラウザーのテスト、公開を順に行う |
| Lean | `lean/Models/TileMerge/`、`scripts/lean_check.py`、`tests/lean_oracle.py` | ルールのモデルと証明、その確認、テストからの呼び出し |

- Python の依存の向きは `rules` → `game` → `screen` → `web` で、左のものは右のものを import しません。`store` は `game` と `web` から使います。
- `js` と `pyodide.ffi` を使うのは `web.py` だけです。ほかは標準ライブラリだけを使い、CPython 3.13 と 3.14 で動きます。

```mermaid
stateDiagram-v2
    Playing --> Playing: 矢印キー
    Playing --> OverShown: 動かせるタイルがなくなる
    OverShown --> OverClosed: 閉じる
    OverShown --> Playing: 新しいゲーム
    OverClosed --> Playing: 新しいゲーム
    Playing --> Playing: 新しいゲーム
```

## Decisions

### Pyodide をサイトに含める
_From: tile-merge-puzzle_
- **Decision**: Pyodide 314.0.8 を使い、そのファイルを公開するサイトに含める。公開の手順で npm から取得し、リポジトリには入れない。
- **Why**: CPython と同じ動きなので、CPython でのテストの結果がブラウザーにも当てはまる。CDN に頼らないので、外部の配信元が止まっても遊べる。

### 画面の内容は HTML の文字列で返す
_From: tile-merge-puzzle_
- **Decision**: `screen.render(view)` が HTML の文字列を返し、`web.py` はそれを `#app` に入れるだけにする。
- **Why**: 画面に何が出るかを、ブラウザーなしで確かめられる。

### 新しいタイルの決め方
_From: tile-merge-puzzle_
- **Decision**: タイル 1 枚につき、`rng.randrange(空きマスの数)` で位置を、続けて `rng.random()` で数字（0.1 未満なら 4、それ以外は 2）を決める。空きマスは、上の行から順に、同じ行の中では左から順に数える。
- **Why**: モデルとの比較テストがこの順を前提にしている。`random.choice` などは、呼び出しの中身が Python の版で変わりうる。

### 最高記録の保存
_From: tile-merge-puzzle_
- **Decision**: localStorage のキー `python2048.best` に、10 進数の文字列で保存する。値がないか読めないときは 0 とする。localStorage が使えないときは、ページを開いている間だけ覚え、エラーは表示しない。
- **Why**: 遊ぶ人のブラウザーに残った値を次の版も読むため、形式を単純にしておく。

### ゲームオーバーの後の操作
_From: tile-merge-puzzle_
- **Decision**: ゲームオーバーの後は矢印キーを受け付けない。表示を閉じてもゲームオーバーのままで、「新しいゲーム」ボタンで次を始める。閉じた表示をもう一度出す方法は作らない。
- **Why**: 閉じる目的は、終わったときの盤面を見ることだけのため（Q-07）。

### 修飾キーを押したままの矢印キー
_From: tile-merge-puzzle_
- **Decision**: Alt、Ctrl、Meta のどれかが押されているときは、矢印キーを受け付けず、ブラウザーの動作も止めない。
- **Why**: 戻る、進むなどのブラウザーのショートカットを妨げないため。

### 独自の見た目
_From: tile-merge-puzzle_
- **Decision**: 背景は暗い紺、タイルの色は数字が大きくなるにつれて青緑から琥珀色、珊瑚色へと変える。ゲーム名は盤面の上に左寄せで置き、スコア、最高記録、「新しいゲーム」ボタンは盤面の下に置く。
- **Why**: 元のゲームの配色と画面構成をまねず、ソースコードとスタイルシートも複製しないため。

### 読み込みの表示と失敗
_From: tile-merge-puzzle_
- **Decision**: 読み込んでいる間は「読み込み中…」、失敗したら「読み込めませんでした。ページを開き直してください。」と表示し、コンソールにも残す。`loadPyodide` の間だけ `fetch` を包み、`.wasm` を受け取れないか、ブラウザーで動かせないときは、失敗として終わらせる。
- **Why**: Pyodide は `pyodide.asm.wasm` の取得の失敗を知らせず、`loadPyodide` が終わらないため、そのままでは「読み込み中…」で止まる。

### ライセンスの表示
_From: tile-merge-puzzle_
- **Decision**: Pyodide とそれに含まれるソフトウェアの説明（`site/pyodide-license.txt`）とライセンス文の写し（`site/licenses/`）をサイトに含め、画面の一番下の「ライセンス」のリンクから開けるようにする。Pyodide の版を変えるときは、この一覧と各文書を確かめ直す。
- **Why**: 各ライセンスが、配布物に表示を含めることを求める。npm の `pyodide` には Pyodide のライセンスのファイルがない（Q-08）。

### 組み立ての出力先の確認
_From: tile-merge-puzzle_
- **Decision**: 出力先のフォルダーが、サイトの材料のフォルダーを含むときは、何も消さずに `ValueError` にする。
- **Why**: 組み立ては出力先の古いファイルを消すため、材料も消えてしまう。

### ブラウザーの部分の自動テスト
_From: tile-merge-puzzle_
- **Decision**: `site/main.js` は、組み立てたサイトを Playwright で本物の Chromium に開いて確かめ、変異テストは StrykerJS の command runner で測る。`web.py` は、`js` と `pyodide.ffi` の最小限の代わりを置いて pytest で確かめる。どちらの道具も開発のときだけ使い、サイトには入らない。
- **Why**: 検証の基準を緩めずに、ブラウザーとの接続が壊れたときに気付けるようにするため（Q-09）。Node.js では、`fetch` を包む部分の本当の動きを確かめられない。

### 公開のワークフローで動かさない確認
_From: tile-merge-puzzle_
- **Decision**: Lean の確認、モデルとの比較テスト、変異テストは、公開のワークフローでは動かさず、手元で動かす。
- **Why**: Lean のある環境が要り、変異テストは時間がかかるため。

### Lean の確認のスクリプト
_From: tile-merge-puzzle_
- **Decision**: `scripts/lean_check.py` そのもののテストは作らず、変異テストとカバレッジの対象から外す。本物の `lean/` に対して動かし、終了コード 0 になることを確かめる。
- **Why**: ユーザーの決定（Q-10）。

## Lean Model
_From: tile-merge-puzzle_

モデル: `lean/Models/TileMerge/`（Lean 4.37.1）。8 つの条件すべてに証明があり、Lean の確認を通っています。
受け入れ条件の番号は、`requirements.md` の要件の番号と条件の番号です（2.1 は R-2 の 1）。

| 条件 | 意味 | 受け入れ条件 |
|---|---|---|
| `sumPreserved` | 動かしても、タイルの数字の合計は変わらない | 2.1, 2.2 |
| `countNotIncreasing` | 動かしても、タイルの枚数は増えない | 2.1, 2.2 |
| `gainZeroIffNoMerge` | 点数が増えないのは、合体が1回も起きなかったときだけ | 2.2, 4.2 |
| `atMostDouble` | 動いた後の数字は、元の最大の数字の2倍を超えない（合体は1回だけ） | 2.3 |
| `slidesToEdge` | 動いた後、どのタイルについても、そこから移動の方向の端までの間に空きマスはない | 2.1 |
| `overIffStuck` | ゲームオーバーの条件は、どの方向にも動かせないことと同じ | 3.1, 3.2 |
| `noSpawnWhenUnchanged` | 盤面が変わらない操作では、新しいタイルも点数もない | 2.6 |
| `oneTileWhenChanged` | 盤面が変わる操作では、新しいタイルがちょうど1枚加わる | 2.5 |

```lean
def sumPreserved : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).1.sum = x.sum

def countNotIncreasing : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).1.count ≤ x.count

def gainZeroIffNoMerge : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).2 = 0 ↔ (move x d).1.count = x.count

def atMostDouble : Prop :=
  ∀ (x : Board) (d : Dir) (M : Nat),
    (∀ v ∈ x.cells, v ≤ M) → ∀ v ∈ (move x d).1.cells, v ≤ 2 * M

def slidesToEdge : Prop :=
  ∀ (x : Board) (d : Dir), packedToward (move x d).1 d

def overIffStuck : Prop :=
  ∀ (x : Board), 0 < x.count → (gameOver x ↔ ∀ d : Dir, (move x d).1 = x)

def noSpawnWhenUnchanged : Prop :=
  ∀ (x : Board) (d : Dir) (k v : Nat), (move x d).1 = x → step x d k v = (x, 0)

def oneTileWhenChanged : Prop :=
  ∀ (x : Board) (d : Dir) (k v : Nat), (move x d).1 ≠ x → 0 < v →
    emptyCells (move x d).1 ≠ [] → (step x d k v).1.count = (move x d).1.count + 1
```

**ルールを述べているが、対応する Lean の条件がない受け入れ条件**
- 1.3（開始時の2枚）、1.4（2 と 4 の確率）: 無作為な選択はモデルの外です。`test_game.py` で確かめます。
- 2.2（同じ数字が2倍の1枚になる）、2.4（端に近いタイルから順に合体）: モデルの `mergeLine` の定義そのものです。条件を書いても定義の言い換えにしかならないため、比較テストで実際のコードと照らし合わせます。
- 4.4、4.7（最高記録の保存、新しいゲーム）: 状態を書き換えるだけの処理で、モデルでは扱いません。`test_game.py` で確かめます。

**証明のない条件**: なし。比較テストは、モデルの関数（`move`、`step`、`over`）ごとに行います。テストは `tests/test_lean_compare.py` にあり、種を変えた 100 回のゲームのすべての操作を、モデルの結果と照らし合わせます。
