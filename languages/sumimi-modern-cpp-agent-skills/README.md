<!--
---
number: 004
id: modern-cpp-agent-skills
slug: modern-cpp-agent-skills

title: "Modern C++ Agent Skills"

subtitle_ja: "Modern C++ 向け GitHub Copilot Agent Skills コレクション"
subtitle_en: "GitHub Copilot Agent Skills Collection for Modern C++"

description_ja: "アーキテクチャ設計・CMake・テスト・静的解析・ドキュメントなど7つのドメイン別 Agent Skills と、それらを参照するカスタムインストラクション（copilot-instructions.md）をセットで提供する Modern C++（C++17）プロジェクトテンプレート。"
description_en: "A Modern C++ (C++17) project template bundling 7 domain-specific Agent Skills — covering architecture, CMake, testing, static analysis, and documentation — together with a custom instructions file (copilot-instructions.md) that references all skills."

category_ja:
  - Modern C++
  - GitHub Copilot
  - Agent Skills
category_en:
  - Modern C++
  - GitHub Copilot
  - Agent Skills

difficulty: 1

tags:
  - cpp17
  - github-copilot
  - agent-skills
  - cmake
  - googletest
  - clang-tidy
  - doxygen

repo_url: "https://github.com/sumimi/modern-cpp-agent-skills"
demo_url: ""

hub: true
---
-->

# Modern C++ Agent Skills

![GitHub Repo stars](https://img.shields.io/github/stars/sumimi/modern-cpp-agent-skills?style=social)
![GitHub forks](https://img.shields.io/github/forks/sumimi/modern-cpp-agent-skills?style=social)
![GitHub last commit](https://img.shields.io/github/last-commit/sumimi/modern-cpp-agent-skills)
![GitHub license](https://img.shields.io/github/license/sumimi/modern-cpp-agent-skills)

**Modern C++ Agent Skills** は、Modern C++ プロジェクトで GitHub Copilot をより効果的に活用するための **Agent Skills・カスタムエージェント コレクション**です。  
アーキテクチャ設計・ビルド設定・テスト・静的解析・ドキュメントなど、C++ 開発の主要領域をカバーする7つのスキルに加え、コードレビューとデバッグ支援に特化した2つのカスタムエージェントを提供します。  
各スキルを束ねるカスタムインストラクション（`copilot-instructions.md`）もセットで提供しており、そのままプロジェクトテンプレートとしても利用できます。

## このリポジトリで学べること

| トピック | 概要 |
|---------|------|
| **Agent Skills** | Copilot が文脈を判断して自動適用する専門知識ガイドの定義・構成方法 |
| **カスタムエージェント** | VS Code Agent モードで呼び出せる専門ペルソナエージェントの設計・実装方法 |
| **Custom Agent Hooks** | ファイル編集後に自動実行する規約検証スクリプトの実装方法（VS Code プレビュー機能） |

---

## 🤖 Agent Skills とは

**Agent Skills** は、AI が関連する場面で読み込む指示・スクリプト・リソースのフォルダー構造を定めた **オープンスタンダード**です。  
GitHub Copilot をはじめとするさまざまな AI システムで利用でき、特定タスクのパフォーマンス向上を目的としています。

> 参照：[エージェントのスキルについて — GitHub Docs](https://docs.github.com/ja/copilot/concepts/agents/about-agent-skills)

本リポジトリはこの仕様に基づき、**Modern C++ 開発向けの Agent Skills コレクション**を提供します。  
各 `SKILL.md` は自己完結した指示セットであり、AI がタスクとの関連性を判断した際に個別に読み込まれます。  
`copilot-instructions.md`（カスタムインストラクション）は、利用可能なスキルとその用途を AI に伝えるマニフェストとして機能します。

```
.github/
├── copilot-instructions.md      # カスタムインストラクション：共通規約と各スキルへの参照を定義
└── skills/
    ├── cpp-architecture/SKILL.md
    ├── cpp-cmake/SKILL.md
    └── ...（各ドメインのスキル）
```

---

## 🎯 カスタムエージェントとは

**カスタムエージェント**（`*.agent.md`）は、Agent Skills とは異なる概念です。  
VS Code の Agent モードで **ユーザーが明示的に選択** して呼び出す、専門ペルソナを持つエージェントです。

| | Agent Skills（`SKILL.md`） | カスタムエージェント（`*.agent.md`） |
|---|---|---|
| **呼び出し方** | 自動（Copilot が文脈で判断） | 明示的（Agent モードで選択） |
| **役割** | 特定領域の知識・ガイドを提供 | 専門ペルソナとして一連のタスクを実行 |
| **定義内容** | 指示・ルール・サンプルコード | ペルソナ・使用ツール・実行手順・行動境界 |

```
.github/
└── agents/
    ├── cpp-reviewer.agent.md   # コードレビュー専門エージェント
    └── cpp-debug.agent.md      # デバッグ支援専門エージェント
```

---

## 🔒 Agent Hooks とは

**Agent Hooks** は、Copilot がツールを実行した直後に自動でスクリプトを呼び出す仕組みです（VS Code プレビュー機能）。  
本リポジトリでは `PostToolUse` Hook として **ガバナンス監査スクリプト** を提供しており、Copilot が `.cpp` / `.hpp` ファイルを編集・作成するたびに C++ 規約違反を自動検出します。

```
Copilot がコードを編集
    ↓
PostToolUse Hook が自動実行（governance-audit.sh）
    ↓
違反を検出 → チャット画面に「Warning from Post-Tool Use hook」を表示
違反なし   → サイレントに続行
```

### 検出ルール

| カテゴリ | 主な検出内容 |
|---------|------------|
| 規約系 | `using namespace std;` / 裸の `new`・`delete` / `NULL` / `typedef` / `#define` 数値定数 / C スタイルキャスト / `#ifndef` ガード |
| 廃止機能 | `std::auto_ptr` / `register` キーワード |
| セキュリティ | `system()` / `gets()` / `strcpy`・`strcat`・`sprintf` / `rand()` / `atoi` 等 |
| スタイル | `memcpy`・`memset` / `std::endl` 多用 / `void*` / `printf`・`fprintf` |

### 有効化方法

VS Code の設定に以下を追加します（`.vscode/settings.json` が推奨）：

```json
{
  "chat.useCustomAgentHooks": true
}
```

> Hooks はプレビュー機能です。設定後も VS Code のバージョンによっては動作しない場合があります。

---

## 🧩 収録スキル一覧

| スキル | 領域 | Copilot が自動適用する場面 |
|--------|------|--------------------------|
| `cpp-architecture` | 設計 | クラス設計・レイヤー分離・インターフェース定義・DI パターンについて質問・実装を依頼したとき |
| `cpp-cmake` | ビルド | CMakeLists.txt の追加・変更、ビルドエラー・リンクエラーの解決、ターゲット追加を依頼したとき |
| `cpp-modern-cpp` | 言語機能 | スマートポインタ・RAII・ラムダ式・`auto`・`optional` など Modern C++(C++17) の機能について実装・確認するとき |
| `cpp-format` | コード品質 | clang-format 整形・clang-tidy 静的解析の警告修正、命名規則の確認・適用を依頼したとき |
| `cpp-docs` | ドキュメント | ファイル・クラス・関数への Doxygen コメントの追加・レビューをするとき |
| `cpp-googletest` | テスト | ユニットテストの作成・モッククラスの設計、`TEST` / `TEST_F` / `EXPECT` の使い方を確認・実装するとき |
| `git-commit` | バージョン管理 | コミットメッセージの作成を依頼したとき |

---

## 🕵️ 収録エージェント一覧

| エージェント名 | ファイル | 用途 |
|--------------|---------|------|
| `C++ Code Reviewer` | `cpp-reviewer.agent.md` | C++17 のコードを設計・規約・セキュリティ・テスタビリティの観点で多角的にレビューする |
| `C++ Debugger` | `cpp-debug.agent.md` | valgrind / AddressSanitizer / GDB を活用してバグ・クラッシュ・メモリ問題を調査・解決する |

### 呼び出し方

VS Code の Copilot Chat を **Agent モード**に切り替え、エージェント一覧から選択します。

```
1. Copilot Chat を開く
2. モードを「Agent」に切り替える
3. エージェント一覧（例：「C++ Code Reviewer」）を選択
4. 通常どおりチャットでリクエストを入力する
```

> **Agent Skills との違い**：スキルは Copilot が自動で読み込みますが、カスタムエージェントはユーザーが意識的に選択します。それぞれを適切に使い分けることで、より高品質なアシストが得られます。

---

## ⚠️ 利用環境の前提

本リポジトリを活用するには以下が必要です。

| 要件 | 内容 |
|------|------|
| GitHub Copilot | 有効なサブスクリプション（Individual / Business / Enterprise） |
| VS Code | [GitHub Copilot 拡張](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot) および [GitHub Copilot Chat 拡張](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot-chat) をインストール済み |
| Agent モード | スラッシュコマンドを使用する場合は VS Code の Copilot Chat で Agent モードを有効化 |
| Hooks（任意） | ガバナンス監査 Hook を使用する場合は `"chat.useCustomAgentHooks": true` を設定 |

> スラッシュコマンドを使わず自然言語でリクエストする場合は、Agent モードは不要です。

---

## 🚀 クイックスタート

### パターン A：既存プロジェクトへ導入する

普段使っているプロジェクトに `.github/` ディレクトリを追加するだけで利用できます。

```bash
# 本リポジトリをクローン
git clone https://github.com/sumimi/modern-cpp-agent-skills.git

# skills/ をコピー
cp -r modern-cpp-agent-skills/.github/skills/ your-project/.github/skills/

# カスタムエージェントをコピー
cp -r modern-cpp-agent-skills/.github/agents/ your-project/.github/agents/

# Hooks をコピー（設定・スクリプトを一括コピー）
cp -r modern-cpp-agent-skills/.github/hooks/ your-project/.github/hooks/

# AGENTS.md をコピー（既存ファイルはスキップ）
cp -n modern-cpp-agent-skills/AGENTS.md your-project/AGENTS.md

# copilot-instructions.md をコピー（既存ファイルはスキップ）
cp -n modern-cpp-agent-skills/.github/copilot-instructions.md your-project/.github/copilot-instructions.md
```

> **`copilot-instructions.md` が既存の場合：**  
> `cp -n` により既存ファイルは上書きされません。その場合は、本リポジトリの `copilot-instructions.md` の内容を既存ファイルの末尾に手動でマージしてください。

### パターン B：C++ プロジェクトテンプレートと組み合わせる

C++17 の開発環境ごとセットアップしたい場合は、ビルド設定を含むプロジェクトテンプレート [modern-cpp-template-learnkit](https://github.com/sumimi/modern-cpp-template-learnkit) と組み合わせて使用します。

```bash
# 1. テンプレートをクローン
git clone https://github.com/sumimi/modern-cpp-template-learnkit.git your-project
cd your-project

# 2. Agent Skills・カスタムエージェント・Hooks・AGENTS.mdを追加
git clone https://github.com/sumimi/modern-cpp-agent-skills.git _skills_tmp
cp -r _skills_tmp/.github/skills/ .github/skills/
cp -r _skills_tmp/.github/agents/ .github/agents/
cp -r _skills_tmp/.github/hooks/ .github/hooks/
cp -n _skills_tmp/AGENTS.md AGENTS.md
cp -n _skills_tmp/.github/copilot-instructions.md .github/copilot-instructions.md
rm -rf _skills_tmp

# 3. ビルド・実行確認
cmake -S . -B build
cmake --build build
./build/bin/main
```

---

## 💡 スキルの呼び出し方

GitHub Copilot はリクエスト内容からスキルを自動選択します。  
VS Code の Agent モードでは、チャットでスキル名をスラッシュコマンドとして指定することも可能です。

**例：`git-commit` スキルを使ってコミットメッセージを作成する**

```
/git-commit #42 ユーザー登録APIの追加
```

`git-commit` スキルは以下の形式でコミットメッセージを生成します：

```
feat: :sparkles: #42 ユーザー登録APIの追加

- UserService に register_user() メソッドを追加
- IUserRepository インターフェースに insert() を定義
- UserServiceTest にユニットテストを追加
```

Issue 番号を省略した場合は、ステージされた変更内容から自動生成します：

```
/git-commit
```

> スラッシュコマンドは VS Code の Agent モード固有の機能です。その他の環境では、チャットでスキル名と要件を自然言語で伝えることで同様に機能します。

---

## 📂 ディレクトリ構成

```
modern-cpp-agent-skills/
├── .github/
│   ├── copilot-instructions.md      # カスタムインストラクション：全リクエストに適用される共通規約
│   ├── agents/                      # カスタムエージェント定義（専門エージェントのペルソナと境界）
│   │   ├── cpp-reviewer.agent.md      # C++ Code Reviewer： 設計・規約・セキュリティ・テスタビリティの観点でレビュー
│   │   └── cpp-debug.agent.md         # C++ Debugger： valgrind / AddressSanitizer / GDB でデバッグ支援
│   ├── hooks/                       # Agent Hooks 設定・実行スクリプト（PostToolUse 後に自動実行）
│   │   ├── governance-audit.json      # Hook イベント設定
│   │   └── governance-audit.sh        # C++ 規約違反を検出するガバナンス監査スクリプト
│   └── skills/                      # Agent Skills コレクション
│       ├── cpp-architecture/SKILL.md  # 3層アーキテクチャ・DI パターン・インターフェース設計
│       ├── cpp-cmake/SKILL.md         # CMake 設定・カスタムターゲット・ビルドエラー解決
│       ├── cpp-modern-cpp/SKILL.md    # Modern C++のプラクティス
│       ├── cpp-format/SKILL.md        # clang-format 整形・clang-tidy 静的解析
│       ├── cpp-docs/SKILL.md          # Doxygen コメント規約
│       ├── cpp-googletest/SKILL.md    # Google Test / Mock によるユニットテスト設計
│       └── git-commit/SKILL.md        # Semantic Commits + Gitmoji コミットメッセージ規約
├── AGENTS.md                        # AI エージェント向け操作ガイド（手順・コマンド・行動境界）
├── LICENSE
└── README.md
```

---

## ✏️ スキルのカスタマイズ

各 `SKILL.md` は直接編集することで、プロジェクト固有のルールや規約に合わせてカスタマイズできます。

**例：`git-commit` スキルをカスタマイズする**

- デフォルトでは日本語のコミットメッセージを生成しますが、英語に変更したい場合は `SKILL.md` 内の言語ルールを編集します
- プロジェクト独自のコミットタイプ（例：`release`）を追加したい場合は、タイプ一覧に追記します

```bash
# スキルファイルを直接編集
vim your-project/.github/skills/git-commit/SKILL.md
```

スキルの追加も可能です。`skills/` 配下に新しいディレクトリと `SKILL.md` を作成し、`copilot-instructions.md` に参照を追記します。

---

## 📘 関連資料

### Agent Skills

| ドキュメント | 内容 |
|------------|------|
| [Agent Skills](https://agentskills.io/home) | Agent Skills 公式サイト（仕様の概要・導入ガイド） |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | Agent Skills 仕様リポジトリ（`SKILL.md` フォーマット定義） |
| [エージェントのスキルについて — GitHub Docs](https://docs.github.com/ja/copilot/concepts/agents/about-agent-skills) | GitHub Copilot における Agent Skills の公式説明 |
| [Copilot customization — VS Code Docs](https://code.visualstudio.com/docs/copilot/copilot-customization) | `copilot-instructions.md` の公式ドキュメント（VS Code） |
| [Agent Skills — VS Code Docs](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | VS Code での Agent Skills の設定・活用方法 |
| [5 tips for writing better custom instructions for Copilot — GitHub Blog](https://github.blog/ai-and-ml/github-copilot/5-tips-for-writing-better-custom-instructions-for-copilot/) | `copilot-instructions.md` の効果的な書き方（プロジェクト概要・技術スタック・規約・構造・リソース） |
| [How to write a great agents.md — GitHub Blog](https://github.blog/ai-and-ml/github-copilot/how-to-write-a-great-agents-md-lessons-from-over-2500-repositories/) | 2,500以上のリポジトリ分析から得た `AGENTS.md` のベストプラクティス |

### Custom Agent Hooks

| ドキュメント | 内容 |
|------------|------|
| [Agent hooks in VS Code (Preview) — VS Code Docs](https://code.visualstudio.com/docs/copilot/customization/hooks) | Hooks の設定・ライフサイクルイベント・入出力形式・使用例の公式リファレンス |
| [Customize AI in Visual Studio Code — VS Code Docs](https://code.visualstudio.com/docs/copilot/copilot-customization) | Copilot カスタマイズ全体のオーバービュー（Skills / Agents / Hooks / MCP の概要） |

### このリポジトリと組み合わせて使う

| ドキュメント | 内容 |
|------------|------|
| [modern-cpp-template-learnkit](https://github.com/sumimi/modern-cpp-template-learnkit) | C++17 プロジェクトテンプレート（ビルド環境・サンプル実装を含む） |

---

## 📄 ライセンス

MIT License – 詳細は [LICENSE](LICENSE) を参照してください。

本リポジトリは自由に利用・改変・再配布が可能です。商用プロジェクトでも無償で使用できます。

---