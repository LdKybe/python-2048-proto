# Requirements Document

## Project Description (Input)
課題 `PY2048-1`（2026-12-28）:

> Pythonを利用したWeb上で利用できる2048プログラムの作成
>
> Pythonを利用してWeb上で利用できる2048プログラムを作成してほしい。

詳細は `brief.md` にあります。

## Introduction
ブラウザーで遊べるゲーム「python2048」をPythonで作成し、GitHub Pagesで公開します。ルールは、タイルを合体させる有名なパズル（元のゲームは「2048」）と同じです。ただし、2048のタイルを作ることはゲームの目的にしません。名前と見た目は、このゲーム独自のものです。

## Boundary Context
- **In scope**: 元のゲームと同じルールのpython2048、矢印キーでの操作、スコアと最高記録、「新しいゲーム」ボタン、GitHub Pagesでの公開
- **Out of scope**:
  - 2048のタイルができたときに、達成したことを知らせる表示（Q-03）
  - 画面の方向ボタンでの操作と、指でなぞる操作。キーボードのない機器では操作できません（Q-04）
  - ページを開き直したときに、前回の続きから再開すること（Q-05）
  - 別のブラウザーや別の機器への最高記録の引き継ぎ（Q-05）
  - 元のゲーム「2048」のソースコードとスタイルシートの複製（brief）
- **Adjacent expectations**: GitHub Pagesで公開するために、ユーザー自身がリポジトリの公開範囲を「公開」に変更します（Q-06）。
- **承認時の確認事項**: 見た目についての指定はありません。配色と画面構成は、元のゲームをまねず、このゲーム独自のものにします。見た目に希望がある場合は、承認の前にお知らせください。

## Requirements

### Requirement 1: ゲームの開始
_Baseline: game-2048 new_
**Objective:** As a 遊ぶ人, I want ページを開いてすぐにゲームを始められること, so that 準備をせずに遊べる

#### Acceptance Criteria
1. The python2048 shall ゲーム名として「python2048」を画面に表示する (Q-01)
2. When ページが開かれたとき, the python2048 shall 新しいゲームを始める (brief, Q-05)
3. When 新しいゲームが始まるとき, the python2048 shall 4×4の盤面の、無作為に選んだ2つのマスにタイルを1枚ずつ置く (brief)
4. When ゲームの開始時の2枚、または操作の後の新しいタイルを置くとき, the python2048 shall タイルの数字を90%の確率で2、10%の確率で4にする (brief)

### Requirement 2: タイルの移動と合体
_Baseline: game-2048 new_
**Objective:** As a 遊ぶ人, I want 矢印キーでタイルを動かして合体させること, so that 元のゲームと同じルールで遊べる

#### Acceptance Criteria
1. When 上下左右いずれかの矢印キーが押されたとき, the python2048 shall すべてのタイルを、ほかのタイルか盤面の端に当たるまで、キーの方向に動かす (brief, Q-04)
2. When 動いたタイルが同じ数字のタイルに当たったとき, the python2048 shall その2枚を、数字が2倍のタイル1枚に合体させる (brief)
3. The python2048 shall 合体してできたタイルを、同じ操作の中ではもう一度合体させない (brief)
4. If 同じ数字のタイルが、移動の方向に沿って3枚以上並んでいる場合, then the python2048 shall 移動する方向の端に近いタイルから順に合体させる (brief)
5. When 操作によって盤面が変わったとき, the python2048 shall 空いているマスから無作為に選んだ1か所に、新しいタイルを1枚置く (brief)
6. If 矢印キーが押されても盤面が変わらない場合, then the python2048 shall 新しいタイルを置かない (brief)

### Requirement 3: ゲームの継続とゲームオーバー
_Baseline: game-2048 new_
**Objective:** As a 遊ぶ人, I want 動かせるタイルがある間は続けて遊べること, so that 2048より大きい数字のタイルも作れる

#### Acceptance Criteria
1. When 空いているマスがなくなり、上下左右に隣り合う同じ数字のタイルもなくなったとき, the python2048 shall ゲームオーバーにして、盤面に重ねて「ゲームオーバー」と表示する (brief, Q-07)
2. While 空いているマス、または上下左右に隣り合う同じ数字のタイルがある間, the python2048 shall ゲームオーバーにせずにゲームを続ける (brief)
3. When 2048のタイルができたとき, the python2048 shall 達成したことを知らせる表示をせずに、そのままゲームを続ける (Q-03)
4. The python2048 shall 2048のタイルを作ることがゲームの目的であるという説明を画面に表示しない (Q-03)
5. When 遊ぶ人が「ゲームオーバー」の表示を閉じたとき, the python2048 shall その表示を消して、ゲームオーバーになったときの盤面を見られるようにする (Q-07)

### Requirement 4: スコア、最高記録、新しいゲーム
_Baseline: game-2048 new_
**Objective:** As a 遊ぶ人, I want スコアと最高記録を見て、いつでも新しいゲームを始められること, so that 上達を確かめながら繰り返し遊べる

#### Acceptance Criteria
1. The python2048 shall 進行中のゲームのスコアを画面に表示する (Q-05)
2. When タイルが合体したとき, the python2048 shall 合体してできたタイルの数字をスコアに加算する (Q-05)
3. The python2048 shall スコアの最高記録を画面に表示する (Q-05)
4. When スコアが最高記録を超えたとき, the python2048 shall そのスコアを新しい最高記録として保存する (Q-05)
5. When 同じブラウザーでページを開き直したとき, the python2048 shall 保存されている最高記録を表示する (Q-05)
6. The python2048 shall 「新しいゲーム」ボタンを、ゲームの進行中もゲームオーバーの後も押せる状態で表示する (Q-05)
7. When 「新しいゲーム」ボタンが押されたとき, the python2048 shall 進行中の盤面を破棄して、新しいゲームを始める (Q-05)

### Requirement 5: Pythonでの作成と公開
_Baseline: game-2048 new_
**Objective:** As a 依頼者, I want Pythonで作成したpython2048をインターネットに公開すること, so that URLを知っている人が遊べる

#### Acceptance Criteria
1. The python2048 shall GitHub Pagesで公開される (Q-02, Q-06)
2. When 公開先のURLがブラウザーで開かれたとき, the python2048 shall そのブラウザーの中で遊べる状態になる (brief, Q-02, Q-06)
3. The python2048 shall タイルの移動、合体、スコアの計算、ゲームオーバーの判定を、Pythonで書かれたプログラムで行う (brief)
4. The python2048 shall 画面の一番下に、ライセンスの案内のファイルへの「ライセンス」という小さなリンクを置く (Q-08)

## Behavior Removals
- none
