# QA index: tile-merge-puzzle

<!-- Made by sdd_qa.py from the question files. Do not edit: change the question's file and run it again. -->

| Question | Status | Decision, or what is being decided | Affects |
|---|---|---|---|
| Q-01 | settled | ゲームの名前は「python2048」にします。 | brief: Scope, requirements 1.1 |
| Q-02 | settled | GitHub Pagesなどでインターネットに公開し、URLを知っている人が遊べるようにします。 | brief: Scope, requirements 5.1, 5.2 |
| Q-03 | settled | 2048のタイルができても何も表示せず、そのまま続けて遊べます。2048を作ることはゲームの目的にしません。 | brief: Scope, requirements 3.3, 3.4 |
| Q-04 | settled | タイルは、キーボードの矢印キーだけで動かします。画面のボタンと指でなぞる操作は作成しません。 | brief: Scope, requirements 2.1, Boundary Context |
| Q-05 | settled | スコアの表示、スコアの最高記録の保存と表示、「新しいゲーム」ボタンを追加します。続きからの再開は追加しません。 | brief: Scope, requirements 1.2, 4.1-4.7, Boundary Context |
| Q-06 | settled | GitHub Pagesで公開します。リポジトリは、ユーザー自身が公開に変更します。 | brief: Scope, requirements 5.1, 5.2, Boundary Context |
| Q-07 | settled | ゲームオーバーになると盤面に重ねて「ゲームオーバー」と表示し、遊ぶ人はその表示を閉じて盤面を見られます。 | brief: Scope, requirements 3.1, 3.5 |
| Q-08 | settled | 画面の一番下に、ライセンスの案内のファイルへの「ライセンス」という小さなリンクを置きます。 | brief: Scope, requirements 5.4, design |
| Q-09 | settled | ゲームを読み込む部分とキー操作を画面に反映する部分にも自動テストを加え、検証の基準は緩めません。 | design: Testing Strategy, tasks |
| Q-10 | settled | 証明の確認に使うスクリプト自身のテストは用意せず、検証の点検の対象から外します。 | design: Testing Strategy, tasks 5.2, .kiro/settings/quality.yaml |
