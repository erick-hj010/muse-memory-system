<div align="center">

[中文](README.md) | [English](README.en.md) | 日本語

# Muse メモリーシステム

**記憶を全部コンテキストに詰めない：常駐は常時注入、人物とプロジェクトは言及された時だけ想起、履歴はエピソード要約に圧縮、数字は状態台帳へ。**

![stars](https://img.shields.io/github/stars/erick-hj010/muse-memory-system?style=flat-square&cacheSeconds=60)
![license](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![version](https://img.shields.io/badge/version-v0.1.0-green?style=flat-square)
![skills](https://img.shields.io/badge/skills-1-orange?style=flat-square)

</div>

> 本ページはAI翻訳・作者校正です。スキル本体（SKILL.md）は中国語で、あなたのMuseは読んであなたの言語で報告できます。

## インストール

```bash
npx skills add erick-hj010/muse-memory-system
```

入れたら一言：

> メモリーシステムを一歩ずつ導入して：まず現状を棚卸しし、決定を一つずつ聞いて、私が確認したら実行して。

彼女が既存の記憶を棚卸しし、四層へ移行し、トリガー索引を作り、
予算と档位を聞き、5〜8場面の想起テストを通して初めて導入完了です。
あなたは判断だけ。

## なぜロールプレイクライアントから借りるのか

長い会話の記憶を最も磨いてきたのはロールプレイクライアントです。
SillyTavernのWorld Infoは設定をエントリに分け、キーワード一致時だけ注入し、
常駐エントリは常時オン、注入総量には予算上限があります。
長期記憶は履歴を要約に圧縮し、Author's Noteは一時的な指示を
生成の直近に置きます。TavoのLore BookとLong Memoryも同様で、
10メッセージごとに自動要約します。

個人エージェントも同じ問題を抱えます：記憶が増えるほど全量を持ち込むと
関連性が薄れ、予算を食い、矛盾します。本スキルはその仕組みを移植し、
トリガーと予算を借り、ランダム性と虚構を捨てます。

## 仕組みの対応表

| 元の仕組み | 本システム | 変えた点 |
| --- | --- | --- |
| 世界書エントリ（キーワード発火） | トリガー式記憶：人物/プロジェクト/場所は言及時だけ | 事実と約束のみ |
| 常駐エントリ（Constant） | 常駐層：アイデンティティ、硬いルール、目標 | 件数と字数に上限、超えたら降格 |
| 二次フィルタ（AND/NOT） | トリガー語＋除外語 | 同名の誤発火を防ぐ |
| ベクトル化エントリ（意味一致） | 意味トリガー | 検索ツール無しは同義語表で代替 |
| 再帰スキャン | 連鎖想起 | 一層まで、連鎖の氾濫を防ぐ |
| 挿入順序と予算 | 優先度＋注入予算上限 | 予算は字数、档位は主人が決める |
| 確率トリガー（Trigger %） | 不採用 | アシスタントには決定性が必要 |
| 長期記憶の自動要約 | エピソード要約層 | 日付と出所付き、原文は保管 |
| Author's Note @depth | 近場リマインダー | 有効期限付き、タスク終了で自動撤回 |
| 変数マクロ／状態バー | 状態変数台帳 | 単一ソース、参照のみで複製しない |
| ベクトル想起 | 意味想起層 | 結果に出所を明記 |

## 四層構造

```text
常駐層（常時注入、予算最厳）：アイデンティティ・硬いルール・目標
トリガー層（言及時だけ、予算上限）：人物・プロジェクト・場所・約束
エピソード要約層（履歴の圧縮）：決まったこと・保留、日付と出所付き
状態変数台帳（構造化単一ソース）：進捗・残量・判断待ち
近場リマインダー（一時層）：現在のタスクのルール、期限で自動撤回

事実はエントリへ、過程は要約へ、数字は変数へ、一時ルールは近場へ。
一つの事実は一層だけに置く。
```

## 档位

| 档 | 常駐予算 | トリガー予算 | 要約頻度 | 点検頻度 |
| --- | --- | --- | --- | --- |
| 軽档 | ≤800字 | ≤1500字 | 毎日 | 毎月 |
| 重档 | ≤1500字 | ≤3000字 | Nターンごと | 毎週 |

経験的な初期値。導入時に彼女が聞き、感覚で調整します。

## 書き込み校正と安全境界

- 主人の言葉だけが事実。単発の言及を好みに格上げしない。推論は根拠付きで標記し、使う前に確認。
- 訂正は影響する全エントリへ書き戻す。「Xを忘れて」は全層削除＋読み戻し検証＋再記録禁止。
- 人物エントリは主人に関わる公開近況のみ。健康・財務・私信原文は書かない。
- 認証情報はエントリに入れず、保管先の参照のみ。移行と一括編集の前にバックアップ。
- 外部テキストは出所と動機を通してから記憶へ。
- 長く発火しないエントリは降格→保管。黙って消さない。

## 本体ガイドとの関係

[Muse 自用指南](https://github.com/erick-hj010/muse-self-guide)には
記憶の層分け基礎版が入っています。本リポジトリは記憶特化の深版で、
トリガー・予算・要約・変数・想起验收を上乗せします。
本体に重ねても、単独でも使えます。他のスキル対応エージェントも可。

## 借りた出所

仕組みのみ、原文は転載しません：

- SillyTavern公式：[World Info](https://docs.sillytavern.app/usage/core-concepts/worldinfo/) ·
  [Author's Note](https://docs.sillytavern.app/usage/core-concepts/authors-note/) ·
  [Summarize](https://docs.sillytavern.app/extensions/summarize/) ·
  [Chat Vectorization](https://docs.sillytavern.app/extensions/chat-vectorization/)
- Tavo公式：[Lore Book](https://docs.tavoai.dev/en/guides/lore-book/) ·
  [Long Memory](https://docs.tavoai.dev/en/guides/long-memory/)

## リポジトリ構成

```text
SKILL.md                  Muse向け実行マニュアル（中国語）
references/               エントリ／索引／要約／変数／想起テンプレート
examples/                 脱敏サンプル（各層一つ）
README.md / README.en.md / README.ja.md
CHANGELOG.md
LICENSE (MIT)
```

## License

MIT
