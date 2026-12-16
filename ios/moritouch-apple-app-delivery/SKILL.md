---
name: apple-app-delivery
description: AppleのビルドをTestFlightへ配信、App Store Connectの情報更新、Beta/App Reviewへの提出、App Store公開を行うときに使う。
---

# Apple App Delivery

依頼されたアプリ・工程・停止点を先に特定し、現在の会話で得た承認の範囲で進める。リポジトリの配信手順とライブ状態から導出できる値は質問しない。パスはこのスキルのルート基準。

## 必要な経路だけを読む

| 依頼・状態 | 参照 |
|---|---|
| 短いTestFlight配信依頼・対象の解決 | [brief-testflight-request](references/brief-testflight-request.md) |
| 初回・manifest未確定・再開 | [開始と対象解決](references/session-start.md) |
| 認証・接続の初期設定、前提不足 | [setup](references/setup.md) |
| app record、署名、capability、テスターの変更 | [provisioning](references/provisioning.md) |
| ビルド・upload | [preflight](references/preflight.md)、[archive/upload](references/archive-upload.md) |
| TestFlight配信・利用可能状態の確認 | [TestFlight](references/testflight.md) |
| App Review・本番公開 | [App Store](references/app-store.md)、[metadata](references/metadata.md) |
| beta Xcode、TestFlight限定scope | [prerelease](references/prerelease-xcode.md) |
| 明示的な内部限定配信の一括依頼 | [internal automation](references/internal-testflight-automation.md) |
| 失敗・upload結果不明・未完了receipt | [failure runbook](references/failure-runbook.md) |

書き込みを含む工程では [安全境界](references/safety-boundaries.md)と[操作別gate](references/operation-gates.md)を読む。単なる説明・ローカル資料の編集のために認証やAppleへの接続を始めない。

## 作業範囲と完了条件

- 通常はstable Xcodeと `APP_STORE` を選び、TestFlight後に同じbuildをApp Storeへ進められるようにする。`TESTFLIGHT_INTERNAL_ONLY` は明示的な内部限定依頼だけ。scope自体は審査提出・公開の許可ではない。
- 現在の会話で既に依頼・承認されたarchive/upload等は、同じ許可を再度求めない。参照資料のapproval記述もこの境界で解釈する。未承認のmetadata・招待・外部審査・App Review・本番公開へ範囲を広げない。
- ツールのdry-run、対象の再取得、操作ごとの確認phraseと `planSha256` は省略しない。対象・scope・停止点が変わる場合だけ未確定事項を確認する。
- `.p8`・JWT・署名URL・秘密値をチャット／Gitへ出さない。アプリを表示名だけで特定せず、bundle ID・platform・version/buildを照合する。
- uploadごとに非公開のprovenance receiptを保存する。結果不明のPOSTは再送せず照合し、receiptを書き換えない。契約・税務・privacy等の法的判断を推定しない。
- 「upload受付」「処理完了」「対象グループで利用可能」「実機確認済み」を区別する。[完了報告](references/completion.md)から依頼に必要な証跡だけを示す。
