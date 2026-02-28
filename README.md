# casual-nare-mcp

**日本語コンテンツスタイルエンジン MCP サーバー**

CASUAL NARE 5.0 スタイルガイドと「海外AI成功者シリーズ」7章構成テンプレートを
[Model Context Protocol (MCP)](https://modelcontextprotocol.io) サーバーとして提供します。

Claude などの AI エージェントから直接スタイルチェック・記事バリデーション・プロンプト生成が可能になります。

---

## 機能一覧

### Resources（静的データ参照）

| URI | 内容 |
|-----|------|
| `casual-nare://style-guide` | CASUAL NARE 5.0 スタイルガイド全文 |
| `casual-nare://article-template` | 7章構成テンプレート全文 |
| `casual-nare://cta` | CTA 固定文（記事末尾用） |

### Tools（処理・評価）

| ツール名 | 機能 |
|---------|------|
| `check_style` | 禁止表現検出・スタイルスコア算出（0〜100） |
| `validate_article_structure` | 7章構成準拠チェック・文字数確認・CTA検出 |
| `apply_casual_nare` | カジュアル変換用プロンプト生成（light / standard / full） |
| `generate_sakimura_comment` | 「サキムラ：」コメント生成プロンプト返却 |

### Prompts（再利用可能テンプレート）

| プロンプト名 | 機能 |
|-------------|------|
| `write_ai_success_article` | 海外AI成功者シリーズ記事フル生成 |
| `write_chapter` | 章単体生成 |
| `tone_check_review` | トーンレビュー |

---

## インストール

### 必要環境
- Python 3.10+
- `pip` または `uv`

### インストール手順

```bash
# リポジトリをクローン
git clone https://github.com/YOUR_USERNAME/casual-nare-mcp.git
cd casual-nare-mcp

# 依存関係をインストール
pip install -e .
```

または `uv` を使う場合:

```bash
uv pip install -e .
```

---

## Claude Code への登録

インストール後、以下のコマンドで Claude Code に登録します:

```bash
claude mcp add casual-nare casual-nare-mcp
```

登録確認:

```bash
claude mcp list
```

---

## 動作確認

### サーバー起動確認

```bash
python -m casual_nare_mcp.server
```

### テスト実行

```bash
pip install pytest
pytest tests/ -v
```

---

## 使用例

### スタイルチェック

Claude に以下のように依頼:

```
check_style ツールを使って、このテキストのスタイルスコアを教えて:
「このシステムはパラダイムシフトを起こし、既存の概念を凌駕する存在です。」
```

期待される出力:
- `violation_count`: 2（パラダイムシフト・凌駕）
- `score`: 50以下
- 修正提案あり

### 記事バリデーション

```
validate_article_structure ツールで記事の構成をチェックして
```

チェック項目:
- ■ 第X章：〜 の章タイトルが7章分あるか
- 各章に「サキムラ：」コメントがあるか
- CTA（メルマガ登録文）が末尾にあるか
- 文字数が3000〜4000文字の範囲内か

### 記事フル生成

```
write_ai_success_article プロンプトを使って、以下の条件で記事を生成して:
- person_name: "Alex Hormozi"
- achievement: "年商100億円、著書70万部"
```

---

## CASUAL NARE 5.0 について

CASUAL NARE 5.0 は、日本語コンテンツをフランク・カジュアルなスタイルで書くための
ライティングルールセットです。

**根本原則:**
- 友達感覚（上から目線NG）
- 共感ベース（「わかる〜」「これマジで」）
- 具体性（抽象表現より数字・事例）

**禁止表現の例:**
- パラダイムシフト
- 支配的優位性
- 〜を凌駕する
- 〜と考えられます

**推奨表現の例:**
- まじか / やばい / 地味にすごい
- 知らないと損 / まだやってないの？
- 試してみて / やってみ

---

## ライセンス

MIT License — 詳細は [LICENSE](./LICENSE) を参照。

---

## Contributing

Issues や PR はお気軽にどうぞ。
日本語コンテンツのスタイルに関する改善提案も歓迎します。
