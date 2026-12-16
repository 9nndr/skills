# Issue 開発のプロセス（issue-design → issue-implementation → epic-retrospective）

3つのスキル（[`issue-design`](../issue-design/SKILL.md)、[`issue-implementation`](../issue-implementation/SKILL.md)、[`epic-retrospective`](../epic-retrospective/SKILL.md)）は、1つの Issue（または Epic の子 Issue）を、設計、実装、振り返りの順に進めるためのものである。前のスキルの成果物を、次のスキルが読む。振り返りでスキルや規則を直し、次の子 Issue で同じ指標を比べる。

[`change-impact-detection`](../change-impact-detection/SKILL.md) は、この流れの外側で、直し漏れをテストで検知する対応を Git 履歴から探す。どこで使うかは「change-impact-detection を入れる場所」の節に書いた。

## 流れの概要

段階だけを並べると次のとおりである。分岐と利用者が決めることは、次の「全体の流れ」に書いた。

```mermaid
flowchart LR
    Issue["Issue"] --> Design["1. 設計<br/>issue-design"]
    Design --> Impl["2. 実装<br/>issue-implementation<br/>（PR ごとに繰り返す）"]
    Impl --> Verify["3. 動作確認<br/>issue-implementation<br/>（全部の PR のマージ後）"]
    Verify --> Retro["4. 振り返り<br/>epic-retrospective"]
    Retro -. "直したスキルと規則で" .-> Next["次の Issue"]
    CID["change-impact-detection<br/>（直し漏れの候補を履歴から探す）"] -. "対応を Issue にする・<br/>設計で参照する" .-> Design
```

## 全体の流れ

```mermaid
flowchart TD
    Issue["Issue / Epic の子 Issue"] --> D1

    subgraph Design["issue-design（設計）"]
        D1["コードを読み、今の作りを確かめる<br/>変える箇所は呼び出し元まで全件挙げる"] --> D2["設計書 README.md と<br/>動作確認チェックリストを書く"]
        D2 --> D3{"未決のことが残っている？"}
        D3 -- "残っている" --> D4["利用者が質問・決定する<br/>設計書に反映し、同じ種類の漏れを探す"]
        D4 --> D3
        D3 -- "空" --> D5["事前の試し（未知の環境依存があるときだけ）<br/>設計のレビュー（別のエージェント。利用者が不要としたら省く）"]
    end

    D5 --> G1{"設計を終える条件を満たす？"}
    G1 -- "満たさない" --> D4
    G1 -- "満たす" --> I1

    subgraph Impl["issue-implementation（実装）"]
        I1["PROGRESS.md を作り<br/>作業の単位を PR の一覧に写す"] --> I2["PR ごとの手順<br/>（下の図）"]
        I2 --> I3{"全部の PR がマージされた？"}
        I3 -- "まだ" --> I2
        I3 -- "された" --> I4["動作確認<br/>（実装とは別のモデルがチェックリストを埋める）"]
        I4 --> I5{"不具合がある？"}
        I5 -- "直す" --> I2
        I5 -- "無い・次の Issue に回す" --> I6["PROGRESS.md と設計書を締める"]
    end

    I6 -- "振り返りを不要と言われなければ" --> R1

    subgraph Retro["epic-retrospective（振り返り）"]
        R1["前回の改善が効いたかを確かめる"] --> R2["会話の記録を集計する<br/>（transcript_stats.py）"]
        R2 --> R2b["記録の外の事実を集める<br/>（PROGRESS.md、レビュー結果、チェックリスト）"]
        R2b --> R3["工程ごとの問題を1件1行にし<br/>最も早く防げた工程と直す場所を決める"]
        R3 --> R4["利用者が入れる改善を決める<br/>（先に「直すところまで」と頼まれていれば待たない）"]
        R4 --> R5["スキル・規則・スクリプトを直し<br/>試しの場面で確かめる"]
        R5 --> R6["振り返りの記録と<br/>feedback-loop.md の指標に1行足す"]
    end

    R6 -. "直したスキルと規則で" .-> Next["次の子 Issue"]
    Next -.-> D1
```

## PR ごとの手順（issue-implementation）

検査は CI と同じ範囲を `pr_check.py` で流す。`pr_gate.py` が push を許すのは、検査の一覧で `optional` でない検査と、`--require` で指定した検査（E2E を足す・直す PR の E2E など）が今のコミットで全部成功していて、流した任意の検査にも失敗や上限時間が無く、作業ツリーにコミットしていない変更も追跡していないファイルも無いときだけである。対象のリポジトリの中に `tasks/` を置くときは、`.git/info/exclude` に足しておく。マージは利用者が行う。

```mermaid
sequenceDiagram
    actor User as 利用者
    participant Agent as 実装するエージェント
    participant Reviewer as レビューのエージェント
    participant Check as pr_check.py
    participant Gate as pr_gate.py
    participant Remote as GitHub / GitLab

    Agent->>Agent: ブランチを切り、実装し、変えた範囲のテストを流す
    Agent->>Reviewer: コミットと狙いを渡す（自分の結論は渡さない）
    Reviewer-->>Agent: 指摘（重要度、ファイルと行、根拠）
    Agent->>Agent: 高と中の指摘を確かめて直し、コミットする
    Agent->>Check: CI と同じ検査を全件流す（バックグラウンド）
    Check-->>Agent: pr-check-*.md（検査ごとの結果の表）
    Agent->>Gate: 検査の一覧と結果のファイルを渡す
    Gate-->>Agent: OK（必須の検査が今のコミットで成功）／NG（理由の一覧）
    Agent->>Remote: OK のときだけ push して PR を出す
    Agent->>User: 報告（流した検査の表、流していないもの、決めてほしいこと）
    User->>Remote: レビューしてマージする
    User->>Agent: 「マージしたので次へ」
```

## change-impact-detection を入れる場所

`change-impact-detection` は1つの Issue の中の工程ではない。リポジトリ全体の履歴を調べ、「直し漏らすとテストが失敗する」状態を作る対応を見つける。見つけた対応は、それ自体を Issue にして、上の流れ（設計 → 実装 → 振り返り）で実装する。使う場面は次の3つである。履歴の集計で候補を出すので、コミットが少ないリポジトリでは組が出ないことがある（そのときは閾値を下げるか、手順5の「集計に出ないもの」から探す）。

```mermaid
flowchart LR
    CID["change-impact-detection<br/>履歴から直し漏れの候補を集計し<br/>いまのコードで確かめる"] --> Record["tasks/{リポジトリ}-change-impact-detection/README.md<br/>（対応するもの・対応を決めていないもの・<br/>対応しないもの・テストでは検知できないもの）"]
    Record -- "1. 対応を Issue にする" --> Design["issue-design"]
    Record -. "2. 変えるファイルの組を参照する" .-> Design
    Design --> Impl["issue-implementation"]
    Impl --> Retro["epic-retrospective"]
    Retro -- "3. 同じ組の直し漏れが<br/>繰り返したら" --> CID
```

| 場面 | いつ | 何をするか |
| --- | --- | --- |
| 1. 対応を Issue にする | 新しい Epic に入る前、修正の PR が続いたとき、定期的な点検のとき | `change-impact-detection` で記録を作り、「対応するもの」を利用者が選んで Issue にする。その Issue は `issue-design` から始める |
| 2. 設計で参照する | `issue-design` の「今の作りを確かめる」 | 記録があれば、変えるファイルと一緒に変わる組を読み、変える場所の一覧と「拒否の分岐とテスト」の表に漏れが無いかを確かめる。記録が古いとき、記録に無い組のことは、`issue-design` の決まりどおり扱う |
| 3. 振り返りから呼ぶ | `epic-retrospective` の「防げた工程と直す場所を決める」 | 横断の決定の漏れは、まず守られていない箇所が0件であることを調べるテストで防ぐ。そのうち同じファイルの組の直し漏れが繰り返すときに、文章の決まりを足す代わりに `change-impact-detection` で検知するテストを探す |

## 成果物と、それを読むスキル

| 成果物 | 置き場所 | 作るスキル | 読むスキル |
| --- | --- | --- | --- |
| 設計書 | `tasks/{リポジトリ}-{Epic番号}/{リポジトリ}-{Issue番号}/README.md`（Epic に属さない Issue は `tasks/{リポジトリ}-{Issue番号}/README.md`） | `issue-design` | `issue-implementation`、`epic-retrospective` |
| 調べた内容の詳細 `investigation.md` | 設計書と同じ場所 | `issue-design`（設計書から移すものが出たとき） | `issue-design` |
| 動作確認チェックリスト | 設計書と同じ場所 | `issue-design`（実装の後に `issue-implementation` が埋める） | `issue-implementation`、`epic-retrospective` |
| 進み具合 `PROGRESS.md` | 設計書と同じ場所 | `issue-implementation` | `epic-retrospective` |
| 検査の結果 `pr-check-{略称}-{n}.md` | 設計書と同じ場所 | `issue-implementation`（`pr_check.py`） | `issue-implementation`（`pr_gate.py`） |
| レビュー結果 | `tasks/reviews/{リポジトリ}-{Issue番号}-{PR の略称、設計のレビューは design}/review.md` | `issue-design`、`issue-implementation` | `epic-retrospective` |
| 振り返りの記録 | 設計書と同じ場所の `{略称}-retrospective.md` | `epic-retrospective` | 次の回の `epic-retrospective` |
| 指標の表 `feedback-loop.md` | Epic のディレクトリ | `epic-retrospective` | 次の回の `epic-retrospective` |
| 試しの場面 `scenarios.md` | Epic のディレクトリ | `epic-retrospective` | 次の回の `epic-retrospective`（スキルや規則を直したときに全部の場面で試す） |
| 直し漏れの調査の記録 | `tasks/{リポジトリ}-change-impact-detection/README.md` | `change-impact-detection` | `issue-design`（今の作りを確かめるとき）。Issue にする対応は利用者が選ぶ |

## 頼み方の例

| 場面 | 頼み方 | 使われるスキル |
| --- | --- | --- |
| 着手する | 「#1234 の設計をして」 | `issue-design` |
| 設計を詰める | 「Q2 は案 A で」「この場合はどうなる？」 | `issue-design` |
| 実装に入る | 「設計が固まったので実装して」 | `issue-implementation` |
| 次の PR へ | 「マージしたので次へ」 | `issue-implementation` |
| 振り返る | 「この Issue の振り返りをして」 | `epic-retrospective` |
| 直し漏れを防ぐ場所を探す | 「履歴から、どこにテストを足せばいいか調べて」 | `change-impact-detection` |

`issue-design` と `issue-implementation` は、レビューの観点とひな形に `pr-review` を使う。`issue-implementation` は、実装の規則に `coding-rules` も使う。どちらも、入っていなければ使わずに進める。

