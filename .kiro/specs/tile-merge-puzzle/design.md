# Design Document

## Overview
**Purpose**: タイルを合体させるパズルゲーム「python2048」を、ブラウザーで遊べるように作ります。ゲームのルールと画面の組み立ては Python で書き、Pyodide（CPython を WebAssembly にしたもの）でブラウザーの中で動かします。GitHub Pages で公開します。

**Users**: 公開先の URL を開いた人が、キーボードの矢印キーで遊びます。

**Impact**: 新しいリポジトリに、ゲームの Python パッケージ、静的なページ、サイトを組み立てるスクリプト、公開のワークフローを追加します。

### Goals
- 要件 1–5 のすべての受け入れ条件を満たすこと
- ルールを Lean のモデルで証明し、比較テストで実際のコードと一致させること
- ブラウザーがなくても、CPython の pytest でゲームの動きと画面の内容を確かめられること

### Non-Goals
- 画面の方向ボタンと、指でなぞる操作（Q-04）
- 続きからの再開と、最高記録の引き継ぎ（Q-05）
- 2048 のタイルを作ったときに、達成したことを知らせる表示（Q-03）
- リポジトリの公開範囲の変更と、Pages の設定（ユーザーが行う。Release の手順）
- 元のゲームのソースコードとスタイルシートの利用

## Boundary Commitments

### This Spec Owns
- ゲームのルール: 移動、合体、新しいタイル、点数、ゲームオーバーの判定（`src/python2048/rules.py`）
- 1回のゲームの状態: 盤面、スコア、最高記録、ゲームオーバーの表示の有無（`src/python2048/game.py`）
- 画面の内容: ゲーム名、盤面、スコア、最高記録、「新しいゲーム」ボタン、「ゲームオーバー」の表示（`src/python2048/screen.py`、`site/style.css`）
- ブラウザーとの接続: キーとボタンの受け取り、画面の書き換え、localStorage（`src/python2048/web.py`、`site/main.js`、`site/index.html`）
- 最高記録の保存の形式: localStorage のキー `python2048.best`、10進数の文字列
- 公開するサイトの組み立て、Pyodide のライセンスの表示、公開のワークフロー（`scripts/build_site.py`、`site/pyodide-license.txt`、`site/licenses/`、`.github/workflows/pages.yml`）
- Lean のモデル `TileMerge`（`lean/`）と、その比較テスト

### Out of Boundary
- リポジトリの公開範囲と、GitHub Pages の公開元の設定（ユーザーが GitHub の画面で行う）
- Pyodide そのもの（公開の手順で npm から取得し、手を加えない）
- キーボードのない機器での操作
- サーバーで Python を動かすこと

### Allowed Dependencies
- 依存の向き: `rules` → `game` → `screen` → `web`（左のものは右のものを import しない）。`store` は `game` と `web` から使う
- `rules`、`game`、`screen`、`store` は Python の標準ライブラリだけを使う（CPython 3.13 と 3.14 で動く範囲）
- `web` だけが Pyodide の `js` と `pyodide.ffi` を使う
- `site/main.js` は Pyodide の `loadPyodide` だけを使う
- テストは pytest 9 を使う。比較テストは `lean/` の実行ファイルを使う
- 公開のワークフローは、GitHub の公式のアクションと、npm から取得した `pyodide@314.0.8` を使う

### Revalidation Triggers
- localStorage のキーや値の形式の変更
- 新しいタイルを置くときの、`random.Random` を呼ぶ順の変更（比較テストが前提にしている）
- Pyodide の版の変更
- `rules` の関数の引数や戻り値の変更、または Lean のモデルの条件や状態の定義の変更
- サイトのファイルの配置（`pyodide/`、`python2048/`）の変更

## Architecture

### Architecture Pattern & Boundary Map

```mermaid
graph TB
    Browser --> MainJs
    MainJs --> Pyodide
    MainJs --> Web
    Web --> Screen
    Web --> Game
    Web --> LocalStore
    Screen --> Game
    Game --> Rules
    Game --> Store
    LocalStore --> Store
    BuildSite --> Site
    Workflow --> BuildSite
    Workflow --> Pages
    CompareTests --> Game
    CompareTests --> Oracle
```

**Architecture Integration**:
- Selected pattern: ルール（純粋関数）、ゲームの状態（クラス）、描画（HTML の文字列を返す関数）、ブラウザー接続を分けます。ブラウザーに依存するのは `web.py` と `main.js` だけです。
- Domain/feature boundaries: ルールは盤面と方向だけを受け取り、乱数や保存を知りません。無作為な選択と保存は `Game` が受け持ちます。
- New components rationale: どれも、ブラウザーなしで確かめられる部分を増やすために分けています。
- Steering compliance: ステアリングの文書はまだありません。

### Technology Stack

| Layer | Choice / Version | Role in Feature | Notes |
|-------|------------------|-----------------|-------|
| Frontend / CLI | HTML、CSS、JavaScript（ES モジュール）、フレームワークなし | ページの枠、見た目、Pyodide の読み込み | `site/` |
| Backend / Services | Python 3.14（Pyodide 314.0.8）、標準ライブラリだけ | ルール、状態、描画、ブラウザー接続 | CPython 3.13 でも動くこと |
| Data / Storage | ブラウザーの localStorage | 最高記録 | キー `python2048.best` |
| Infrastructure / Runtime | GitHub Pages、GitHub Actions、npm（`pyodide@314.0.8` の取得だけ） | 公開 | `.github/workflows/pages.yml` |
| Verification | pytest 9、Lean 4.37.1 | テスト、ルールの証明と比較 | `tests/`、`lean/` |

## Design Decisions

- **Decision**: Pyodide 314.0.8 を使い、そのファイルを公開するサイトに含める。公開の手順で `npm pack pyodide@314.0.8` で取得し、リポジトリには入れない。
  - **Why**: CPython と同じ動きなので、CPython のテストの結果がブラウザーにも当てはまる。CDN に頼らないので、外部の配信元が止まっても遊べる（5.2）。
  - **Not chosen**: PyScript（層が1つ増え、既定で CDN を使う）。Brython（CPython ではなく、テストの結果が当てはまる保証が弱い）。CDN からの読み込み（外部に依存する）。
- **Decision**: 画面は `screen.render(view) -> str` が HTML の文字列で返し、`web.py` はそれを `#app` に入れるだけにする。
  - **Why**: 画面に何が出るか（1.1、3.1、3.3、3.4、3.5、4.1、4.3、4.6）を、ブラウザーなしで確かめられる。
  - **Not chosen**: `web.py` で DOM の部品を1つずつ操作する（CPython でテストできない）。
- **Decision**: 新しいタイル1枚につき、`rng.randrange(空きマスの数)` で位置を、続けて `rng.random()` で数字（0.1 未満なら 4、それ以外は 2）を決める。空きマスは、上の行から順に、同じ行の中では左から順に数える。
  - **Why**: 比較テストが、置かれたマスから、それが何番目の空きマスか（モデルの `k`）を逆算して、モデルの `step` と照らし合わせられる。テストは種を固定した `random.Random` を渡すだけでよい。
  - **Not chosen**: `random.choice` と `random.choices`（呼び出しの中身が Python の版で変わりうる）。
- **Decision**: 公開するサイトに、Pyodide とそれに含まれるソフトウェアのライセンスの表示を置く。`site/pyodide-license.txt`（このプロジェクトが書く説明）と、`site/licenses/` の中のライセンス文（元の文書をそのまま写したもの）を、組み立てで `out_dir` に写す。内容は「Data Models」の「ライセンスの表示」。
  - **Why**: npm の `pyodide@314.0.8` には `LICENSE` のファイルがない（tarball の 14 個のファイルで確認）。MPL-2.0 は、実行できる形で配布するときに、ライセンスと、ソースコードの入手先を知らせることを求める。Pyodide に含まれる CPython 3.14.2 の PSF License は、ライセンスの文書と著作権の表示を残すことを求める。BSD や MIT のライセンスの部品（zstd、Emscripten の実行部分、musl libc など）は、配布物にその表示を含めることを求める。
  - **Not chosen**: Pyodide の `LICENSE` を npm から取る（tarball にない）。公開の手順で GitHub から取得する（公開のたびに外部の取得が増え、取得先の変化で失敗しうる）。
- **Decision**: 最高記録は localStorage のキー `python2048.best` に、10進数の文字列で保存する。値がない、数字でない、負の数のときは 0 とする。localStorage が使えないときは、ページを開いている間だけ覚えておき、エラーは表示しない。
  - **Why**: 一度公開すると、遊ぶ人のブラウザーに残った値を次の版も読む。形式を単純にしておく。
  - **Not chosen**: JSON での保存（今は値が1つだけ）。Cookie（サーバーに送られる）。
- **Decision**: 見た目はこのゲーム独自のものにする。背景は暗い紺にし、タイルの色は数字が大きくなるにつれて青緑から琥珀色、珊瑚色へと変える。ゲーム名は盤面より上に左寄せで置き、スコア、最高記録、「新しいゲーム」ボタンは盤面より下に置く。スタイルシートは一から書く。
  - **Why**: ブリーフの制約（元のゲームの配色と画面構成をまねない。ソースコードとスタイルは複製しない）。
  - **Not chosen**: 元のゲームの配色（ベージュと茶色、オレンジ系のタイル）と、スコアを盤面の上に並べる構成。
- **Decision**: ゲームオーバーの後は、矢印キーを受け付けない。「ゲームオーバー」の表示を閉じても、ゲームオーバーのまま（盤面は見えるが動かない）。「新しいゲーム」ボタンで次のゲームを始める（4.6、4.7）。
  - **Why**: 3.1、3.5 と 4.6、4.7 の組み合わせ。閉じた表示をもう一度出す方法は要件にないため、作らない。
- **Decision**: `site/main.js` は、Playwright（`@playwright/test` 1.66.1）で本物のブラウザー（Chromium）に組み立てたサイトを開いて確かめ、変異テストは StrykerJS（`@stryker-mutator/core` 10.3.0）の command runner でそのテストを動かして測る（Q-09）。どちらも開発のときだけの依存関係として `package.json` の `devDependencies` に版を固定して書き、`package-lock.json` を入れる。
  - **Why**: `main.js` はブラウザーのモジュールで、Pyodide を `import` し、`pyodide.asm.wasm` の取得をブラウザーの `fetch` で行う。Node.js では Pyodide が wasm をファイルから読むため、`fetch` を包む部分を通らない。StrykerJS には Playwright 用の test runner がないが、command runner は、選んだ変異の番号を環境変数 `__STRYKER_ACTIVE_MUTANT__` でテストのコマンドに渡す。テストは、ページを開く前に `globalThis.__stryker__ = { activeMutant }` をページに入れ（`page.addInitScript`）、ブラウザーの中の変異を有効にする。この組み合わせで `site/main.js` の 49 個の変異が測れることを、作業用のフォルダーで確かめた（4つのテストで、途中の 24 個までに 14 個が気づかれ、3 個が時間切れ、7 個が残った。テストは1つ約 0.2–2.5 秒。テストの時間の上限を 90 秒にしたときの見込みで、全体は約 20 分）。
  - **Not chosen**: Node.js で `document` と `fetch` の代わりを置いて動かす（`fetch` を包む部分の本当の動きを確かめられない）。StrykerJS の jest、mocha、vitest の runner（ブラウザーで動かせない）。Playwright のカバレッジの集計（変換の道具がもう1つ要る）。
- **Decision**: Lean の確認のスクリプト `scripts/lean_check.py` そのものは、テストで確かめない（Q-10）。スクリプトは変えずに使い続け、本物の `lean/` に対して動かして終了コード 0 になることを、これまでどおり検証に含める。`.kiro/settings/quality.yaml` で、このファイルだけを変異テストとカバレッジの対象から外す（「Testing Strategy」の「Quality settings」）。
  - **Why**: ユーザーの決定（「こっちでは、そのスクリプト自身は検証しなくていいよもう。」）。
- **Decision**: ページを読み込んでいる間は「読み込み中…」と表示し、読み込みに失敗したら「読み込めませんでした。ページを開き直してください。」と表示する。
  - **Why**: Pyodide の読み込み（約 13 MB）の間、画面が空のままにならないようにする。
  - **Not chosen**: 何も表示しない（壊れているように見える）。

## File Structure Plan

### Directory Structure
```
pyproject.toml                  # 新規: pytest の設定（pythonpath = src と .、マーク boundary）。依存関係は pytest だけ
.gitignore                      # 新規: _site/、package/、Pyodide の tarball（*.tgz）、__pycache__/、.pytest_cache/、node_modules/、test-results/、playwright-report/、reports/、.stryker-tmp/、_site_test/ を除く
README.md                       # 新規: 遊び方、手元での動かし方、テスト（pytest、ブラウザーのテスト、変異テスト）と Lean の実行
package.json                    # 新規: 開発のときだけの依存関係（@playwright/test 1.66.1、@stryker-mutator/core 10.3.0。版を固定）と、スクリプト test:browser、test:mutation。"private": true
package-lock.json               # 新規: npm install で作る
playwright.config.mjs           # 新規: testDir tests/browser、globalSetup、1つのテストの時間の上限 15 秒、環境変数 CHROME_PATH があればそのブラウザーを使う
stryker.config.mjs              # 新規: mutate site/main.js、testRunner command（npx playwright test）、coverageAnalysis off、レポートは reports/mutation/
.kiro/settings/quality.yaml     # 新規: 「Testing Strategy」の「Quality settings」の内容
src/python2048/
├── __init__.py                 # 新規: 空
├── rules.py                    # 新規: Direction、move、is_game_over、empty_cells（純粋関数）
├── game.py                     # 新規: Game、View（状態と無作為な選択）
├── store.py                    # 新規: BestScoreStore（Protocol）、parse_best、MemoryStore
├── screen.py                   # 新規: render(view) -> str（HTML の文字列）
└── web.py                      # 新規: Pyodide だけで動くブラウザー接続（LocalStorageStore、main）
site/
├── index.html                  # 新規: ページの枠（#app、読み込み中の表示、main.js の読み込み、#app の外の一番下にライセンスへのリンク）
├── style.css                   # 新規: 独自の配色と配置
├── main.js                     # 新規: Pyodide を読み込み、python2048 のファイルを置き、web.main() を呼ぶ
├── pyodide-license.txt         # 新規: Pyodide とそれに含まれるソフトウェアのライセンスの説明（Data Models の「ライセンスの表示」）
└── licenses/                   # 新規: ライセンス文の写し（元の文書のまま。Data Models の「ライセンスの表示」）
scripts/
├── build_site.py               # 新規: build(out_dir, pyodide_dir) で公開するサイトを組み立てる
└── lean_check.py               # 新規: Lean の確認（lake build、禁止語、#print axioms）
.github/workflows/pages.yml     # 新規: main への push でテスト、組み立て、Pages への公開
tests/
├── conftest.py                 # 新規: 共通の部品（MemoryStore を使う Game の作成）
├── lean_oracle.py              # 新規: 比較テスト用。tilemerge-oracle を起動して問い合わせる
├── test_rules.py               # 新規: rules.move の例
├── test_game.py                # 新規: Game を通したルール、スコア、最高記録、ゲームオーバー
├── test_screen.py              # 新規: render の内容
├── test_build_site.py          # 新規: build の出力（boundary）
├── test_web.py                 # 新規: web.main を、ページの最小限の代わり（`js` と `pyodide.ffi`）で動かす
├── test_lean_compare.py        # 新規: Game とモデルの比較（boundary）
└── browser/                    # 新規: site/main.js のブラウザーのテスト（Playwright。pytest は集めない）
    ├── global-setup.mjs        # 組み立ての `python scripts/build_site.py --pyodide ${PYODIDE_DIR:-package} --out _site_test` を動かす
    ├── server.mjs              # _site_test を配る HTTP サーバー。テストごとに応答を切り替える
    └── main.spec.mjs           # 読み込みと失敗の表示のテスト
lean/                           # 作成済み: Lean のモデル TileMerge（Defs、Statements、Proofs、Oracle、README）
```

### Modified Files
- なし（新しいリポジトリ）

### Components and their files
| Component | File | Requirements |
|---|---|---|
| Rules | `src/python2048/rules.py` | 2.1–2.6, 3.1, 3.2, 4.2 |
| Game | `src/python2048/game.py` | 1.2–1.4, 2.1–2.6, 3.1–3.3, 3.5, 4.1–4.7 |
| Store | `src/python2048/store.py` | 4.3–4.5 |
| Screen | `src/python2048/screen.py`、`site/style.css` | 1.1, 3.1, 3.3–3.5, 4.1, 4.3, 4.6 |
| Web | `src/python2048/web.py`、`site/main.js`、`site/index.html` | 1.2, 2.1, 3.5, 4.5, 4.6, 4.7, 5.2, 5.3, 5.4 |
| BuildSite | `scripts/build_site.py` | 5.1–5.3 |
| Workflow | `.github/workflows/pages.yml` | 5.1, 5.2 |
| Oracle | `lean/Models/TileMerge/Oracle.lean`、`tests/lean_oracle.py` | 2.1–2.6, 3.1, 3.2, 4.2 |
| LeanCheck | `scripts/lean_check.py` | 2.1–2.6, 3.1, 3.2, 4.2 |

## System Flows

```mermaid
sequenceDiagram
    participant User
    participant Web
    participant Game
    participant Rules
    participant Screen
    User->>Web: 矢印キー
    Web->>Game: press key
    Game->>Rules: move cells direction
    Rules-->>Game: new cells and gained
    Game->>Game: 盤面が変わったら新しいタイルを置き、スコアと最高記録を更新
    Game->>Rules: is_game_over
    Game-->>Web: View
    Web->>Screen: render View
    Screen-->>Web: HTML
    Web-->>User: 画面を書き換える
```

```mermaid
stateDiagram-v2
    Playing --> Playing: 矢印キー
    Playing --> OverShown: 動かせるタイルがなくなる
    OverShown --> OverClosed: 閉じる
    OverShown --> Playing: 新しいゲーム
    OverClosed --> Playing: 新しいゲーム
    Playing --> Playing: 新しいゲーム
```

- `OverShown` と `OverClosed` では矢印キーを受け付けません。

## Requirements Traceability

| Requirement | Summary | Components | Interfaces | Flows |
|-------------|---------|------------|------------|-------|
| 1.1 | ゲーム名 python2048 | Screen | `render` | — |
| 1.2 | ページを開くと新しいゲーム | Game, Web | `Game(...)`、`web.main` | — |
| 1.3 | 無作為な2マスに1枚ずつ | Game | `Game(...)`、`new_game` | — |
| 1.4 | 2 が 90%、4 が 10% | Game | `Game(...)`、`press` | — |
| 2.1 | 矢印キーの方向に滑る | Rules, Game, Web | `press` | キーの流れ |
| 2.2 | 同じ数字が2倍の1枚に | Rules | `press` | — |
| 2.3 | 合体は1回だけ | Rules | `press` | — |
| 2.4 | 端に近い方から合体 | Rules | `press` | — |
| 2.5 | 盤面が変わったら1枚置く | Game | `press` | キーの流れ |
| 2.6 | 変わらなければ置かない | Game | `press` | — |
| 3.1 | ゲームオーバーの表示 | Rules, Game, Screen | `press`、`render` | 状態の図 |
| 3.2 | 動かせる間は続く | Rules, Game | `press` | 状態の図 |
| 3.3 | 2048 でも表示せず続ける | Game, Screen | `press`、`render` | — |
| 3.4 | 目的の説明を出さない | Screen | `render` | — |
| 3.5 | 表示を閉じて盤面を見る | Game, Screen, Web | `close_game_over`、`render` | 状態の図 |
| 4.1 | スコアの表示 | Game, Screen | `view`、`render` | — |
| 4.2 | 合体の数字を加算 | Rules, Game | `press` | — |
| 4.3 | 最高記録の表示 | Game, Screen | `view`、`render` | — |
| 4.4 | 超えたら保存 | Game, Store | `press` | — |
| 4.5 | 開き直しても表示 | Game, Store, Web | `Game(...)` | — |
| 4.6 | ボタンをいつでも押せる | Screen, Web | `render` | 状態の図 |
| 4.7 | 盤面を捨てて新しいゲーム | Game, Web | `new_game` | 状態の図 |
| 5.1 | GitHub Pages で公開 | BuildSite, Workflow | `build` | — |
| 5.2 | URL を開くと遊べる | BuildSite, Web | `build` | — |
| 5.3 | ルールは Python | Rules, Game, BuildSite | `build` | — |
| 5.4 | 一番下の「ライセンス」のリンク | Web（`site/index.html`）、Screen（`site/style.css`） | `build` | — |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Key Dependencies (P0/P1) | Contracts |
|-----------|--------------|--------|--------------|--------------------------|-----------|
| Rules | ルール | 盤面と方向から次の盤面と点数を決める | 2.1–2.6, 3.1, 3.2, 4.2 | なし | Service |
| Game | 状態 | 1回のゲームの状態と無作為な選択、最高記録 | 1.2–1.4, 2.x, 3.1–3.3, 3.5, 4.x | Rules (P0), Store (P0) | Service, State |
| Store | 保存 | 最高記録を読み書きするための取り決め（インターフェース） | 4.3–4.5 | なし | Service |
| Screen | 画面 | View を HTML の文字列にする | 1.1, 3.1, 3.3–3.5, 4.1, 4.3, 4.6 | Game の View (P0) | Service |
| Web | ブラウザー接続 | キーとボタンを Game に渡し、画面を書き換える。ページの枠とライセンスへのリンク | 1.2, 2.1, 3.5, 4.5–4.7, 5.2, 5.4 | Pyodide (P0), Game, Screen (P0) | — |
| BuildSite | 公開 | 公開するファイル一式を組み立てる | 5.1–5.3 | Pyodide のファイル (P0) | Service |
| Workflow | 公開 | テスト、組み立て、Pages への公開 | 5.1, 5.2 | GitHub Actions (P0), npm (P1) | Batch |
| Oracle | 検証 | モデルの結果を返す実行ファイルと、その呼び出し | 2.x, 3.1, 3.2, 4.2 | Lean 4.37.1 (P0) | Service |
| LeanCheck | 検証 | Lean の確認を1つのコマンドで行う | 2.x, 3.1, 3.2, 4.2 | Lean 4.37.1 (P0) | Batch |

### ルールと状態

#### Rules

| Field | Detail |
|-------|--------|
| Intent | 盤面と方向から、次の盤面と加わる点数を決める（Lean のモデル `TileMerge` と同じルール） |
| Requirements | 2.1–2.6, 3.1, 3.2, 4.2 |

**Responsibilities & Constraints**
- 盤面は長さ 16 の `tuple[int, ...]`（上の行から順に、同じ行の中では左から順）。空きは 0。
- 乱数、保存、画面を知らない。標準ライブラリだけを使う。

**Contracts**: Service [x] / API [ ] / Event [ ] / Batch [ ] / State [ ]

##### Service Interface
```python
Cells = tuple[int, ...]  # 長さ 16

class Direction(Enum):
    LEFT = "L"
    RIGHT = "R"
    UP = "U"
    DOWN = "D"

def move(cells: Cells, direction: Direction) -> tuple[Cells, int]:
    """方向に滑らせて合体させた盤面と、合体でできたタイルの数字の合計を返す。"""

def is_game_over(cells: Cells) -> bool:
    """空きがなく、上下左右に隣り合う同じ数字もないとき True。"""

def empty_cells(cells: Cells) -> list[int]:
    """空きマスの位置（0..15）を小さい順に返す。"""
```
- Preconditions: `len(cells) == 16`、各値は 0 以上。違うときは `ValueError`。
- Postconditions: `move` の結果は Lean の `move` と一致する（比較テスト）。
- Invariants: Lean の条件 8 つ（`## Lean Model`）。

#### Game

| Field | Detail |
|-------|--------|
| Intent | 1回のゲームの状態を持ち、キーとボタンの操作を受けて View を返す |
| Requirements | 1.2–1.4, 2.1–2.6, 3.1–3.3, 3.5, 4.1–4.7 |

**Responsibilities & Constraints**
- 作られたときに最高記録を `parse_best(store.read())` で読み、新しいゲームを始める（1.2、4.5）。
- 新しいタイルは「Design Decisions」の順で `rng` を呼んで置く。

**Dependencies**
- Outbound: Rules — 移動とゲームオーバーの判定 (P0)
- Outbound: Store — 最高記録の読み書き (P0)

**Contracts**: Service [x] / API [ ] / Event [ ] / Batch [ ] / State [x]

##### Service Interface
```python
@dataclass(frozen=True)
class View:
    cells: tuple[int, ...]     # 長さ 16、空きは 0
    score: int
    best: int
    game_over: bool            # ゲームオーバーになっている
    game_over_shown: bool      # 「ゲームオーバー」の表示を出している

ARROW_KEYS: dict[str, Direction] = {
    "ArrowLeft": Direction.LEFT, "ArrowRight": Direction.RIGHT,
    "ArrowUp": Direction.UP, "ArrowDown": Direction.DOWN,
}

class Game:
    def __init__(self, rng: random.Random, store: BestScoreStore) -> None: ...
    def press(self, key: str) -> View: ...
    def new_game(self) -> View: ...
    def close_game_over(self) -> View: ...
    def view(self) -> View: ...
```
- `press`: `key` が `ARROW_KEYS` にないとき、またはゲームオーバーのときは何もしない。盤面が変わったら新しいタイルを1枚置き、点数を加え、スコアが最高記録を超えたら `best` を更新して `store.write(str(best))` を呼ぶ。その後ゲームオーバーなら `game_over` と `game_over_shown` を True にする。
- `new_game`: 盤面を捨て、スコアを 0、`game_over` と `game_over_shown` を False にして、空の盤面にタイルを2枚置く。最高記録は変えない。
- `close_game_over`: `game_over_shown` を False にする。`game_over` は変えない。
- `view`: 今の状態を返す。

##### State Management
- State model: 盤面、スコア、最高記録、`game_over`、`game_over_shown`。状態の図は「System Flows」。
- Persistence & consistency: 最高記録だけを Store に保存する。盤面とスコアは保存しない（Q-05）。

#### Store

| Field | Detail |
|-------|--------|
| Intent | 最高記録を読み書きするための取り決め（インターフェース）と、保存された文字列の読み方 |
| Requirements | 4.3–4.5 |

**Contracts**: Service [x]

##### Service Interface
```python
class BestScoreStore(Protocol):
    def read(self) -> str | None: ...      # 保存されている文字列。ないときは None
    def write(self, text: str) -> None: ...

def parse_best(text: str | None) -> int:
    """10進数の 0 以上の整数ならその値、それ以外は 0。Game が使う。"""

class MemoryStore:
    """メモリーだけに文字列を覚える BestScoreStore。localStorage が使えないときと、テストで使う。
    MemoryStore(initial: str | None = None)"""
```

### 画面とブラウザー

#### Screen（summary）
- `render(view: View) -> str` は `#app` の中身の HTML を返します。
  - 盤面の上: ゲーム名「python2048」（1.1）。
  - 盤面: 4×4 のマス。タイルの数字と、数字ごとの class（`tile v2` … `v2048`、それより大きい数字は `tile vbig`）。
  - 盤面の下: 「スコア」と「最高記録」の値（4.1、4.3）、「新しいゲーム」ボタン（`data-action="new-game"`、いつも押せる。4.6）。
  - `game_over_shown` が True のとき: 盤面に重ねて「ゲームオーバー」と「閉じる」ボタン（`data-action="close"`）（3.1、3.5）。
  - 2048 のタイルができても、それを知らせる文と、2048 を作ることが目的だという説明は出さない（3.3、3.4）。
- 値は `html.escape` を通します。

#### 見た目（`site/style.css`）
- 背景 `#14213d`（暗い紺）、文字 `#e5e7eb`。盤面 `#22335a`、空きマス `#2c3f6b`、角の丸み 10px、マスの間隔 10px。
- タイルの色（文字色）: 2 `#5eead4`（`#0f172a`）、4 `#2dd4bf`、8 `#14b8a6`、16 `#0ea5e9`（`#f8fafc`）、32 `#6366f1`、64 `#8b5cf6`、128 `#f59e0b`（`#0f172a`）、256 `#f97316`、512 `#fb7185`、1024 `#f43f5e`（`#f8fafc`）、2048 `#e11d48`、`vbig` `#be123c`。
- 配置: 縦に並べる。上にゲーム名（左寄せ、太字）、中央に盤面（最大幅 420px、画面が狭いときは画面の幅に合わせる）、盤面の下にスコアと最高記録の2つの箱を横に並べ、その右に「新しいゲーム」ボタン。
- 「ゲームオーバー」の表示は、盤面の上に半透明の紺（`rgba(20, 33, 61, 0.85)`）を重ね、中央に文字と「閉じる」ボタンを置く。
- 画面の一番下の「ライセンス」のリンク（`footer.site-footer a`）: 小さな文字（0.75rem）、灰色（`#94a3b8`）、中央寄せ。
- 元のゲームのスタイルシートは使わない。

#### Web（summary）
- `web.main(rng: random.Random | None = None)`: `Game(rng or random.Random(), LocalStorageStore())` を作り、`#app` に `render(game.view())` を入れる。`site/main.js` は引数なしで呼ぶ。`rng` は、テストが種を固定するためだけの引数（コードの小さな変更。タスク 4.7）。
  - `keydown`: Alt、Ctrl、Meta のどれかが押されているとき（`altKey`、`ctrlKey`、`metaKey` のどれかが真）は何もしない（`press` も `preventDefault` も呼ばない）。ブラウザーの戻る・進む（Alt+←、Alt+→）などのショートカットを妨げないため。それ以外で `ARROW_KEYS` のキーなら、ページのスクロールを止めて（`preventDefault`）`press` を呼び、画面を書き換える。
  - `#app` の `click`: 押された要素の `data-action` が `new-game` なら `new_game`、`close` なら `close_game_over` を呼び、画面を書き換える。
- `site/index.html` は、`<main id="app">` の後ろ（`#app` の外）に `<footer class="site-footer"><a href="pyodide-license.txt">ライセンス</a></footer>` を置く（5.4）。`web.py` と `main.js` が書き換えるのは `#app` の中だけなので、リンクは読み込み中も、読み込みに失敗したときも、ゲーム中も残る。
- `LocalStorageStore`: `read` は `localStorage.getItem("python2048.best")`、`write` は `setItem("python2048.best", text)`。どちらも例外のときは、メモリーに覚えた文字列を使う。
- `site/main.js`: `#app` に「読み込み中…」を出したまま、`loadPyodide({ indexURL: "./pyodide/" })` を呼ぶ。`python2048/manifest.json` にあるファイルを取得して Pyodide のファイルシステムの `/home/pyodide/python2048/` に書き、`pyodide.pyimport("python2048.web").main()` を呼ぶ。失敗したら「読み込めませんでした。ページを開き直してください。」と出す。
  - Pyodide は `pyodide.asm.wasm` を取得できなかったときに失敗を知らせず、`loadPyodide` が終わらない。そのため `loadPyodide` の間だけ `fetch` を包み、`.wasm` の取得で、HTTP の失敗、受け取りの失敗、`WebAssembly.validate` が偽のどれかなら、読み込みを失敗として終わらせる。`loadPyodide` が終わったら、元の `fetch` に戻す。

### 公開

#### BuildSite

| Field | Detail |
|-------|--------|
| Intent | 公開するファイル一式を1つのフォルダーに組み立てる |
| Requirements | 5.1–5.3 |

**Contracts**: Service [x] / Batch [x]

##### Service Interface
```python
PYODIDE_FILES: tuple[str, ...] = (
    "pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm",
    "python_stdlib.zip", "pyodide-lock.json",
)

def build(out_dir: Path, pyodide_dir: Path) -> list[Path]:
    """out_dir に site/ の中身、python2048/*.py と manifest.json、pyodide/ を置き、置いたファイルを返す。"""
```
- Preconditions: `out_dir` が、サイトの材料のフォルダー（`site/`、`src/python2048/`、`pyodide_dir`）のどれも含まない。含むときは、何も消さずに `ValueError`（`out_dir` の中の古いファイルを消すと、材料も消えるため）。`pyodide_dir` に `PYODIDE_FILES` がすべてある。足りないときは `FileNotFoundError`（足りないファイル名を含む）。
- Postconditions: `out_dir/index.html`、`out_dir/style.css`、`out_dir/main.js`、`out_dir/pyodide-license.txt`、`out_dir/licenses/` の 6 つのファイル（`site/` の中身はすべて、同じ配置で写す）、`out_dir/python2048/{__init__,rules,game,store,screen,web}.py`、`out_dir/python2048/manifest.json`（Python のファイル名の一覧）、`out_dir/pyodide/<PYODIDE_FILES>`。`out_dir` に前からあったファイルは消す。
- コマンド: `python scripts/build_site.py --pyodide <dir> --out <dir>`。

#### Workflow（`.github/workflows/pages.yml`）
- Trigger: `main` への push と、手動の実行（`workflow_dispatch`）。
- 手順: checkout → Python 3.14 → `pip install "pytest>=9,<10"` → `pytest --ignore=tests/test_lean_compare.py` → `npm pack pyodide@314.0.8` を展開 → `python scripts/build_site.py --pyodide package --out _site` → `actions/configure-pages` → `actions/upload-pages-artifact`（`_site`）→ `actions/deploy-pages`。
- 権限: `pages: write`、`id-token: write`、`contents: read`。同時に1つだけ動かす（`concurrency: pages`）。
- 比較テストは Lean が要るため、ワークフローでは動かさない。
- 組み立ての後、公開の前に、`actions/setup-node` → npm ci → `npx playwright install --with-deps chromium` → `npm run test:browser`（`PYODIDE_DIR=package`） を動かす。ブラウザーのテストは公開するページの読み込みを確かめるもので、10 秒ほどで終わる（ブラウザーの取得を含めて 1–2 分）。失敗したら公開しない。
- 変異テスト（`npm run test:mutation`）は、手で動かすだけにする。1回に約 20 分かかり、公開のたびに要るものではないため。
- ブラウザーのテストと変異テストの道具は `node_modules/` にだけ入り、組み立ては `site/`、`src/python2048/`、Pyodide のファイルだけを写すので、公開するサイトには入らない（`test_build_site.py` が出力のファイルの一覧を確かめる）。

### 検証

#### Oracle と LeanCheck（summary）
- `tests/lean_oracle.py`: `Oracle` クラス。`lean/.lake/build/bin/tilemerge-oracle` を1つ起動し、1行ずつ問い合わせる（`move`、`step`、`over`、`lean/Models/TileMerge/README.md` の形式）。実行ファイルがないときは、テストを失敗させる（飛ばさない）。
- `scripts/lean_check.py`: `lean/` で `lake build` を動かし、`Defs.lean`、`Statements.lean`、`Proofs.lean` に `sorry`、`axiom`、`native_decide`、`unsafe`、`partial` がないこと、`Statements.lean` の条件ごとに `<name>_proved` があること、`#print axioms` が `propext`、`Classical.choice`、`Quot.sound` だけであることを確かめる。すべて満たせば終了コード 0。

## Data Models

### Domain Model
- 盤面: 長さ 16 の整数の並び（0 は空き、それ以外は 2 の累乗）。
- ゲーム: 盤面、スコア（0 以上）、最高記録（0 以上、スコア以上を保つ）、`game_over`、`game_over_shown`（`game_over` が False のときは必ず False）。

### Physical Data Model
- localStorage: キー `python2048.best`、値は 10進数の文字列（例 `"1200"`）。値がない、または読めないときは 0。

### ライセンスの表示
- `site/pyodide-license.txt`（このプロジェクトが書く。日本語と英語）に、次を書く。
  - このサイトの `pyodide/` には、Pyodide 314.0.8 のファイル（`PYODIDE_FILES`）が、手を加えずに入っている。
  - Pyodide は Mozilla Public License 2.0 で提供されている。ライセンス文: https://www.mozilla.org/MPL/2.0/ と、ソースコードの中の https://github.com/pyodide/pyodide/blob/f37a18559ae11c5f371beb1c9462a13a663fc461/LICENSE
  - Pyodide 314.0.8 のソースコード: https://github.com/pyodide/pyodide/tree/f37a18559ae11c5f371beb1c9462a13a663fc461（npm の `pyodide@314.0.8` が記録しているコミット）
  - Pyodide には、次のソフトウェアが含まれている。
    - CPython 3.14.2（Python Software Foundation License Version 2）: `licenses/python-LICENSE.txt`。CPython に組み込まれたソフトウェア（expat、libffi、libmpdec、mimalloc、zlib など）のライセンス: `licenses/python-incorporated-software.rst`
    - Zstandard 1.5.7（BSD License）: `licenses/zstd-LICENSE.txt`
    - Emscripten 5.0.3 の実行部分（MIT License と University of Illinois/NCSA Open Source License）: `licenses/emscripten-LICENSE.txt`
    - Emscripten の C の標準ライブラリーのもとになった musl libc（MIT License）: `licenses/musl-COPYRIGHT.txt`
    - CPython に含まれる HACL*（MIT License。`Doc/license.rst` には載っていない）: `licenses/hacl-LICENSE.txt`
    - hiwire（Mozilla Public License 2.0、Pyodide のプロジェクトの一部）、XZ Utils 5.2.2 の liblzma と SQLite 3.39.0（パブリックドメイン）、bzip2（配布物に表示を含める条件はない）
- `site/licenses/` には、次の文書をそのまま写す（取得元。どれも raw.githubusercontent.com から取得できることを確かめた）。
  - `python-LICENSE.txt`: https://raw.githubusercontent.com/python/cpython/v3.14.2/LICENSE
  - `python-incorporated-software.rst`: https://raw.githubusercontent.com/python/cpython/v3.14.2/Doc/license.rst
  - `zstd-LICENSE.txt`: https://raw.githubusercontent.com/python/cpython-source-deps/zstd-1.5.7/LICENSE
  - `emscripten-LICENSE.txt`: https://raw.githubusercontent.com/emscripten-core/emscripten/5.0.3/LICENSE
  - `musl-COPYRIGHT.txt`: https://raw.githubusercontent.com/emscripten-core/emscripten/5.0.3/system/lib/libc/musl/COPYRIGHT（`emscripten-LICENSE.txt` は、musl libc については、このファイルの場所を示すだけで、文を含まない）
  - `hacl-LICENSE.txt`: https://raw.githubusercontent.com/python/cpython/v3.14.2/Modules/_hacl/Hacl_Hash_SHA2.c の先頭のコメントにある MIT License の文（1–22 行目。コメントの記号 `/*`、` *`、`*/` を除く）
- Pyodide の版を変えるときは、この一覧と各文書を確かめ直す（Revalidation Triggers の「Pyodide の版の変更」）。

### Data Contracts & Integration
- `python2048/manifest.json`: `{"files": ["__init__.py", "game.py", "rules.py", "screen.py", "store.py", "web.py"]}`（名前の順）。

## Error Handling

### Error Strategy
- 矢印以外のキー: 何もしない。
- ゲームオーバーの後の矢印キー: 何もしない。
- localStorage が使えない、値が読めない: 0 または覚えている値で続ける。エラーは表示しない。
- Pyodide やゲームのファイルの読み込みに失敗（`pyodide.asm.wasm` を取得できないときを含む。「Web（summary）」）: 「読み込めませんでした。ページを開き直してください。」と表示する。
- 組み立ての出力先が、サイトの材料のフォルダーを含む: 何も消さずに `ValueError`。
- `rules` に長さ 16 でない盤面や負の値: `ValueError`（プログラムの誤り）。

### Monitoring
- 読み込みの失敗は、ブラウザーのコンソールに `console.error` で残す。

## Testing Strategy

### Test Interfaces

| Interface | Contract | Status | Fixed value | Calls | Requirements |
|-----------|----------|--------|-------------|-------|--------------|
| `python2048.rules.move` | 「Components and Interfaces」の Rules（`move(cells, direction) -> tuple[Cells, int]`）。画面に出す値を計算する関数として、テストから直接呼ぶ（`rules/test-rules.md` の例外） | New | `((-1,) * 16, -1)` | — | 2.1, 2.2, 2.3, 2.4, 4.2 |
| `python2048.game.Game` | 「Components and Interfaces」の Game（`__init__(rng, store)`、`press`、`new_game`、`close_game_over`、`view` が `View` を返す） | New | どのメソッドも `View(cells=(-1,)*16, score=-1, best=-1, game_over=False, game_over_shown=False)` を返す | `python2048.rules.move` | 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 3.1, 3.2, 3.3, 3.5, 4.1, 4.2, 4.3, 4.4, 4.5, 4.7 |
| `python2048.screen.render` | `render(view: View) -> str` | New | `"<p>SKELETON python2048</p>"` | — | 1.1, 3.1, 3.3, 3.4, 3.5, 4.1, 4.3, 4.6 |
| `site/main.js` | `index.html` が読み込むモジュール。ページを開くと、「Web（summary）」のとおりに Pyodide とゲームのファイルを読み込んで `python2048.web.main` を呼ぶ。失敗すると `#app` に「読み込めませんでした。ページを開き直してください。」を出し、`console.error` で内容を出す。`loadPyodide` の後は `fetch` を元に戻す | Existing | — | `python2048.web.main`（Pyodide の中で） | 1.2, 5.2 |
| `scripts.build_site.build` | 「Components and Interfaces」の BuildSite | New | `out_dir/SKELETON.txt` だけを書き、`[out_dir / "SKELETON.txt"]` を返す | — | 5.1, 5.2, 5.3, 5.4 |
| `scripts.build_site.main` | 組み立てのコマンドが引数を渡す関数（`main() -> None`）。`sys.argv` の `--pyodide <dir>` と `--out <dir>`（どちらも必須）を読み、`build(out, pyodide)` を呼んで、標準出力に `<out> に <置いたファイルの数> 個のファイルを置きました。` を出す。どちらかの引数がないときは、足りない引数の名前を標準エラーに出して `SystemExit`（コード 2）になり、何も書かない | Existing | — | `scripts.build_site.build` | 5.1 |
| `python2048.web.main` | 「Web（summary）」の `web.main(rng=None)`。`js.document` の `#app` に描画し、`document` の `keydown` と `#app` の `click` を受け付け、最高記録を `js.localStorage` に読み書きする | Extended | —（加える `rng` は Game に渡すだけで、新しい振る舞いがないため、固定値を返す形の段階はない） | `python2048.game.Game`、`python2048.screen.render` | 1.2, 2.1, 3.5, 4.3, 4.4, 4.5, 4.6, 4.7 |

- `site/main.js` は、ブラウザーのテスト（`tests/browser/`、Playwright）が、組み立てたサイトを本物のブラウザーで開いて確かめます（Q-09）。pytest の対象にはしません。`web.py` は、`tests/test_web.py` が、ページの最小限の代わりを `sys.modules` の `js` と `pyodide.ffi` に入れて、CPython で `web.main` を呼びます（「Test Boundaries」）。実装のときには、Node.js の Pyodide で、`document` と `localStorage` の最小限の代わりを用意して `web.main()` を動かし、最初の描画、矢印キー（`preventDefault` が呼ばれること。Alt、Ctrl、Meta を押したままの矢印キーでは、盤面が変わらず `preventDefault` も呼ばれないこと）、2つのボタン、最高記録の書き込みと読み込みと、`site/main.js` の読み込みの流れを確かめます（tasks.md のタスク 4.1 と 4.5 の完了の条件）。公開した後は、Release の手順でページを開いて確かめます。

### Test Boundaries

| Boundary | Real check | Fake | Requirements |
|----------|------------|------|--------------|
| Starting a process（`tests/lean_oracle.py` の `Oracle` が `tilemerge-oracle` を起動） | 比較テスト `tests/test_lean_compare.py`（mark `boundary`）。モデルとの比較には実物が要る | なし（ほかのテストはモデルを使わない） | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 3.1, 3.2, 4.2 |
| Writing a file（`build(out_dir, pyodide_dir)` が `out_dir` に書く） | `tests/test_build_site.py` の2つのテスト（mark `boundary`）が、一時フォルダーに組み立てて読み返す。`build` を直接呼ぶものと、`main` を同じプロセスで呼ぶもの（`main` は `build` を通して実際に書き、その書き込みを置き換える手段はない） | なし（ほかの `build` と `main` のテストは、何かを書く前に失敗する場合だけを確かめる） | 5.1, 5.2, 5.3 |
| Starting a process（組み立てのコマンド `python scripts/build_site.py` をプロセスとして起動する。公開のワークフローがこうして動かす） | `tests/test_build_site.py` の1つのテスト（mark `boundary`）が、一時フォルダーを引数にしてコマンドを起動し、終了コード 0 と標準出力の文を確かめる | ほかのテストは、`sys.argv` を差し替えて、同じプロセスで `main` を呼ぶ | 5.1 |
| Writing a file（最高記録の保存。`Game` の引数 `store: BestScoreStore`。ブラウザーでは localStorage） | none: localStorage はブラウザーの中にしかない。Release の手順で、ページを開き直して確かめる | `python2048.store.MemoryStore` | 4.3, 4.4, 4.5 |
| ブラウザーのページ（`web.py` が import する `js` の `document`、`#app`、イベント、`localStorage` と、`pyodide.ffi` の `create_proxy`、`JsException`。localStorage は Writing a file にあたる。ページそのものは画面で、Python にはページがないため、画面の部品をテストのプロセスで動かすための代わりを置く） | none in pytest: 本物は Pyodide とブラウザーの中にしかない。タスク 4.1 の Node.js の Pyodide での確認と、Release の手順で確かめる | `tests/test_web.py` の最小限の代わり: `getElementById("app")` だけが要素を返す `document`、受け付けた関数を種類ごとに覚える `addEventListener`（`create_proxy` を通っていない関数は、本物の Pyodide と同じく受け付けない）、`preventDefault` の呼び出しを数えるイベント、`setItem` を記録し、値がないときは `None` でない値（本物の `null` にあたる）を返し、例外を投げるようにもできる `localStorage`（読むキーは、別のキーに値を置くと最高記録 0 で始まることで確かめる）、`localStorage` そのものがない `js` | 1.2, 2.1, 3.5, 4.3, 4.4, 4.5, 4.6, 4.7 |
| Network and HTTP ports（ページが `site/main.js` の `fetch` と Pyodide で、組み立てたサイトをテストの HTTP サーバーから取得する） | ブラウザーのテストのすべて（Playwright のタグ `@boundary`）。ブラウザーの中のコードは、本物のページとして開くほかに動かす手段がない | テストのサーバー（`tests/browser/server.mjs`）の応答の切り替え: 指定したファイルを 404 にする、`.wasm` を HTTP 500 にする、`.wasm` の `Content-Length` を送ってから中身の途中で接続を切る、`.wasm` に wasm でない中身を返す、`.wasm` の応答をテストが許すまで止める | 1.2, 5.2 |
| Starting a process（Playwright がブラウザーを起動する。global setup が `python scripts/build_site.py` を起動して `_site_test` に書く） | ブラウザーのテストのすべて | なし | 1.2, 5.2 |

### What verifies each criterion
- **1.1** `render`: 出力にゲーム名「python2048」がある（`test_screen.py`）。
- **1.2** `Game`: 作った直後の `view()` に、タイルが2枚、スコア 0、`game_over` が False（`test_game.py`）。ページを開いたときの動きは Release の手順。
- **1.3** `Game`: 種を変えた 200 回の `Game(...)` と `new_game()` で、毎回2枚が別のマスにあり、選ばれたマスが 16 か所すべてに散らばる（`test_game.py`）。
- **1.4** `Game`: 種を固定して置いた 20000 枚のタイル（開始時と操作の後）のうち、4 の割合が 0.09 以上 0.11 以下で、2 と 4 以外がない（`test_game.py`）。
- **2.1, 2.2, 2.3, 2.4** `rules.move`: 決めた盤面の例を確かめる（`test_rules.py`）。例: 行 `[2,2,2,2]` を左 → `[4,4,0,0]` と 8 点、`[2,2,2,0]` を右 → `[0,0,2,4]`、`[4,4,8,0]` を左 → `[8,8,0,0]`、`[2,0,0,2]` を左 → `[4,0,0,0]`、同じ並びを列に置いて上と下に動かす例。`Game.press`: 矢印キーの名前ごとに、その方向に動く（`test_game.py`）。比較テスト（`test_lean_compare.py`）が、種を変えた多くのゲームで、すべての操作の結果をモデルの `step` と照らし合わせる。
- **2.5, 2.6** `Game.press`: 盤面が変わった操作の後はタイルが1枚増え、それが空いていたマスにある。変わらない操作の後は盤面もスコアも同じ（`test_game.py`、比較テスト）。
- **3.1, 3.2** `Game.press`: 種を固定してゲームオーバーまで遊び、`game_over` が True になった盤面に空きも隣り合う同じ数字もないこと、それまでの盤面ではどちらかがあることを、テストの中で数えて確かめる。ゲームオーバーになった操作の後は `game_over_shown` も True（`test_game.py`）。比較テストの `over` がモデルと照らし合わせる。`render`: `game_over_shown` が True なら「ゲームオーバー」が出る（`test_screen.py`）。
- **3.3** `Game.press`: 2048 のタイルができた後も `game_over` は False で、次の操作を受け付ける（`test_game.py`）。`render`: 2048 のタイルがある View の出力に、達成を知らせる文がない（`test_screen.py`）。
- **3.4** `render`: どの View の出力にも「2048 を作る」ことを目的とする説明がない（`test_screen.py`）。
- **3.5** `Game.close_game_over`: `game_over_shown` が False になり、盤面と `game_over` は変わらない（`test_game.py`）。`render`: 閉じた後の出力に「ゲームオーバー」がなく、盤面がある（`test_screen.py`）。
- **4.1, 4.2** `Game.press`: 合体の後のスコアが、合体でできた数字の合計だけ増える（例: `[4,4,0,0]` を左で 8 点）（`test_rules.py`、`test_game.py`、比較テスト）。`render`: スコアの値が出る（`test_screen.py`）。
- **4.3, 4.4** `Game`: スコアが最高記録を超えると `best` が同じ値になり、`MemoryStore` に10進数の文字列で保存される。超えない間は保存しない（`test_game.py`）。`render`: 最高記録の値が出る（`test_screen.py`）。
- **4.5** `Game`: `MemoryStore("1200")` で作った `Game` の `best` が 1200。`MemoryStore("abc")`、`MemoryStore("-5")`、`MemoryStore()` では 0（`test_game.py`）。ブラウザーでの保存は Release の手順。
- **4.6** `render`: どの View（進行中、ゲームオーバーの表示中、閉じた後）の出力にも、押せる「新しいゲーム」ボタン（`data-action="new-game"`、`disabled` なし）がある（`test_screen.py`）。
- **4.7** `Game.new_game`: 進行中とゲームオーバーの後の両方で、盤面が新しい2枚になり、スコア 0、`best` は変わらない（`test_game.py`）。
- **5.1, 5.2, 5.3** `build`: 出力に `index.html`、`main.js`、`style.css`、`pyodide-license.txt`、`licenses/` の 6 つのファイル、`python2048/` の Python のファイルと `manifest.json`、`pyodide/` のファイルがそろう。Pyodide のファイルが足りないと `FileNotFoundError`、出力先がサイトの材料のフォルダーを含むと `ValueError`（`test_build_site.py`、1つは mark `boundary`）。公開と URL での動作は Release の手順。
- **5.1** `main`: `--pyodide` と `--out` を渡すと、`--out` のフォルダーにサイトができ、標準出力に、置いたファイルの数を含む `<out> に <数> 個のファイルを置きました。` が出る。`--pyodide` と `--out` のそれぞれがないとき、`SystemExit`（コード 2）になり、標準エラーに足りない引数の名前が出て、出力先に何も書かれない。コマンドとして起動しても同じ文が出て、終了コードが 0（`test_build_site.py`。実際にサイトを書く2つ、同じプロセスで呼ぶものとコマンドとして起動するものは mark `boundary`）。
- **5.4** `build`: 組み立てた `index.html` で、`<main id="app">` の終わりより後ろに、`href="pyodide-license.txt"` で文字が「ライセンス」のリンクがあり、そのリンク先のファイルが出力にある（`test_build_site.py`）。画面の一番下に小さく出ることは Release の手順で確かめる。

### Lean comparison tests
- `test_lean_compare.py`（mark `boundary`）: 使った種を出力したうえで、種を変えた 100 回のゲームで、ゲームオーバーまでの各 `press` の結果を、モデルの結果と照らし合わせる。キーは種を固定した乱数で選ぶ。
  - 盤面が変わった操作: 置かれたマスから、それが何番目の空きマスか（モデルの `k`）を逆算し、`step D k v <前の盤面>` の盤面と点数が `Game` の結果と一致する。
  - 盤面が変わらない操作: `step` が元の盤面と 0 点を返す。
  - 移動: 押す前の盤面に対する `move D <盤面>` の盤面と点数が、`Game` の結果から新しいタイル1枚を除いた盤面と、加わった点数に一致する（盤面が変わらない操作では、元の盤面と 0 点）。
  - 各操作の後: `over <盤面>` が `view().game_over` と一致する。
  - 入力には、合体あり、合体なし、変わらない操作、ゲームオーバーのすべての場合が含まれる。テストはそれぞれの場合が起きた回数を数え、どれかが 0 回なら失敗する。
- Lean の確認: `python scripts/lean_check.py` が終了コード 0。

### Tests of the browser connection and the Lean check
- Lean の確認のスクリプトそのもののテストは作らない（Q-10）。Lean の確認は、本物の `lean/` で `python scripts/lean_check.py` を動かして確かめる（「Lean comparison tests」の最後の項目）。
- **1.2, 5.2** `site/main.js`（`tests/browser/main.spec.mjs`、Chromium、`_site_test` をテストのサーバーで配る）: 各テストは、ページを開く前の `fetch` を覚えておき、終わりに `globalThis.fetch` がそれと同じであることを確かめる。
  - 開始: `.wasm` の応答を止めている間は `#app` に「読み込み中…」があり、許すと `#app` に「python2048」と2枚のタイルが出て、矢印キーで盤面が変わる。`console.error` は出ない。
  - 失敗の表示: 次のそれぞれで、`#app` に「読み込めませんでした。ページを開き直してください。」が出て、`console.error` が出る。`pyodide/pyodide.mjs` が 404。`python2048/manifest.json` が 404。ゲームのファイルの1つ（`python2048/rules.py`）が 404。`.wasm` が HTTP 500。`.wasm` の中身の途中で接続が切れる。`.wasm` の中身が wasm でない。どれも 15 秒の上限より前に表示が出る（`loadPyodide` が終わらないまま止まらない）。
- **1.2, 2.1, 3.5, 4.3–4.7** `web.main`（`test_web.py`、種を固定した `rng`）: 呼んだ直後に `#app` にゲーム名と2枚のタイルが入る。矢印キーで盤面が書き換わり `preventDefault` が1回呼ばれる。矢印以外のキーと、Alt、Ctrl、Meta のそれぞれを押したままの矢印キーでは、`#app` が変わらず `preventDefault` も呼ばれない。`data-action` が `new-game` と `close` の要素の `click` がゲームに渡り（ゲームオーバーまで進めて「閉じる」を押すと表示が消える）、`data-action` のない要素の `click` では何も変わらない。`localStorage` の `python2048.best` に `"1200"` があると最高記録 1200 で始まり、`null` にあたる値や読めない値では 0。スコアが最高記録を超えると `setItem("python2048.best", <スコア>)` が呼ばれる。`getItem` と `setItem` が例外を投げるときと、`js` に `localStorage` がないときも、ゲームが始まり、矢印キーを受け付け、例外は外に出ない。

### Quality settings
`.kiro/settings/quality.yaml` は、次の内容にする（タスク 4.8 で作る）。範囲、しきい値、上限、規則は、プラグインの既定のままにする。`targets` を書くのは、`site/main.js` の変異テストに StrykerJS を使うことと、`scripts/lean_check.py` を外すこと（Q-10）を決めるためだけ。

```yaml
version: 1
coverage:
  task: none
  final: all
  threshold: 90
mutation:
  task: none
  final: diff
function_size:
  complexity: 10
  statements: 50
  arguments: 5
  nesting: 5
rules:
  exclusion_reason: true
  lint_suppression: true
  loosened_settings: true
  function_size_tool: true
targets:
  - name: python
    root: .
    include: ['src/**/*.py', 'scripts/**/*.py']
    exclude: ['scripts/lean_check.py']   # Q-10: Lean の確認のスクリプトそのものは確かめない。本物の lean/ で動かして確かめる
  - name: site
    root: .
    include: ['site/main.js']
    exclude: []
    mutation: [npx, stryker, run]
```
- `python` の変異テストは、`mutation` を書かないので、プラグインの `scripts/sdd_mutate.py` で測る。カバレッジは、どちらの対象も、`coverage` を書かないので、`rules/quality.md` の順で測る。`site/main.js` はブラウザーだけが動かすコードで、ブラウザーのテストはカバレッジを出さないため、「測っていない」として、それを動かすブラウザーのテストの名前を挙げる。
- `scripts/lean_check.py` は、変異テストとカバレッジの両方から外れる。Q-10 はスクリプトそのものをテストで確かめないという決定で、テストがないファイルのカバレッジを測っても 0% になるだけのため。ほかのファイルは外さない。

## Security Considerations
- 画面に出す値は数字だけですが、`render` は `html.escape` を通します。
- localStorage に入れるのは最高記録の数字だけです。個人の情報は扱いません。
- 公開のワークフローの権限は、Pages への公開に要るものだけにします。

## Performance & Scalability
- 最初の読み込みは約 13 MB（Pyodide）。2回目からはブラウザーのキャッシュが効きます。
- 1回の操作の処理（ルール、描画）は 16 マスだけなので、Pyodide の中でも目に見える遅れはありません。

## Lean Model

モデル: `lean/Models/TileMerge/`（Lean 4.37.1）。8 つの条件すべてに証明があり、Lean の確認を通っています。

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

**証明のない条件**: なし。比較テストは、モデルの関数（`move`、`step`、`over`）ごとに行います。内容は「Lean comparison tests」に書いたとおりです。
