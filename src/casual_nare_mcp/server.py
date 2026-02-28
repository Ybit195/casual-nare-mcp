"""
Casual NARE MCP Server
======================
FastMCP server exposing the CASUAL NARE 5.0 style guide and
海外AI成功者シリーズ article template as MCP resources, tools, and prompts.
"""

import os
import re
from mcp.server.fastmcp import FastMCP

# 「著者名：」コメントの著者名。環境変数 COMMENT_AUTHOR で上書き可能。
COMMENT_AUTHOR = os.environ.get("COMMENT_AUTHOR", "サキムラ")

from .data.style_guide import (
    STYLE_GUIDE_TEXT,
    FORBIDDEN_EXPRESSIONS,
    RECOMMENDED_EXPRESSIONS,
)
from .data.article_template import (
    ARTICLE_TEMPLATE_TEXT,
    CTA_TEXT,
    CHAPTER_TITLE_PATTERN,
    CTA_PATTERN,
    MIN_CHARS,
    MAX_CHARS,
    REQUIRED_CHAPTERS,
)

mcp = FastMCP(
    "casual-nare-mcp",
    instructions=(
        "日本語コンテンツのスタイルチェックと記事生成を支援するサーバーです。"
        "CASUAL NARE 5.0スタイルガイドと海外AI成功者シリーズのテンプレートを提供します。"
    ),
)

# ──────────────────────────────────────────────
# Resources
# ──────────────────────────────────────────────

@mcp.resource("casual-nare://style-guide")
def get_style_guide() -> str:
    """CASUAL NARE 5.0 スタイルガイド全文を返す。"""
    return STYLE_GUIDE_TEXT


@mcp.resource("casual-nare://article-template")
def get_article_template() -> str:
    """海外AI成功者シリーズ 7章構成テンプレート全文を返す。"""
    return ARTICLE_TEMPLATE_TEXT


@mcp.resource("casual-nare://cta")
def get_cta() -> str:
    """記事末尾に挿入するCTA固定文を返す。"""
    return CTA_TEXT


# ──────────────────────────────────────────────
# Tools
# ──────────────────────────────────────────────

@mcp.tool()
def check_style(text: str) -> dict:
    """
    テキストのCASUAL NARE 5.0スタイル準拠度をチェックする。

    Args:
        text: チェックしたい日本語テキスト

    Returns:
        score (0-100), violations (禁止表現リスト), recommendations (推奨表現の使用状況)
    """
    violations = []
    for expr in FORBIDDEN_EXPRESSIONS:
        if expr in text:
            count = text.count(expr)
            violations.append({"expression": expr, "count": count})

    found_recommended = []
    for expr in RECOMMENDED_EXPRESSIONS:
        if expr in text:
            found_recommended.append(expr)

    # スコア算出: 違反1件につき-10点、推奨表現1件につき+5点（最大+30）
    violation_penalty = len(violations) * 10
    recommendation_bonus = min(len(found_recommended) * 5, 30)
    score = max(0, min(100, 70 - violation_penalty + recommendation_bonus))

    return {
        "score": score,
        "grade": _score_to_grade(score),
        "violations": violations,
        "violation_count": len(violations),
        "recommended_found": found_recommended,
        "recommendation_count": len(found_recommended),
        "summary": _build_style_summary(score, violations, found_recommended),
    }


def _score_to_grade(score: int) -> str:
    if score >= 90:
        return "S"
    if score >= 75:
        return "A"
    if score >= 60:
        return "B"
    if score >= 40:
        return "C"
    return "D"


def _build_style_summary(score: int, violations: list, recommended: list) -> str:
    parts = [f"スタイルスコア: {score}/100"]
    if violations:
        exprs = ", ".join(v["expression"] for v in violations)
        parts.append(f"禁止表現 {len(violations)}件検出: {exprs}")
    else:
        parts.append("禁止表現: なし ✓")
    if recommended:
        parts.append(f"推奨表現 {len(recommended)}件使用中")
    else:
        parts.append("推奨表現: まだ使われていません")
    return " / ".join(parts)


@mcp.tool()
def validate_article_structure(text: str) -> dict:
    """
    記事が7章構成テンプレートに準拠しているか検証する。

    Args:
        text: 検証したい記事テキスト

    Returns:
        is_valid, chapter_count, sakimura_count, has_cta, char_count, issues
    """
    char_count = len(text)

    # 章タイトル検出
    chapters = re.findall(CHAPTER_TITLE_PATTERN, text)
    chapter_count = len(chapters)

    # 著者コメント検出（COMMENT_AUTHOR：パターン）
    author_pattern = re.escape(COMMENT_AUTHOR) + r"[：:：]"
    sakimura_count = len(re.findall(author_pattern, text))

    # CTA検出
    has_cta = bool(re.search(CTA_PATTERN, text))

    issues = []
    if chapter_count < REQUIRED_CHAPTERS:
        issues.append(f"章数が不足しています（{chapter_count}/{REQUIRED_CHAPTERS}章）")
    if sakimura_count < REQUIRED_CHAPTERS:
        issues.append(
            f"「{COMMENT_AUTHOR}：」コメントが不足しています（{sakimura_count}/{REQUIRED_CHAPTERS}個）"
        )
    if not has_cta:
        issues.append("CTA（メルマガ登録文）が見つかりません")
    if char_count < MIN_CHARS:
        issues.append(f"文字数が少ないです（{char_count}文字 / 推奨{MIN_CHARS}〜{MAX_CHARS}文字）")
    elif char_count > MAX_CHARS:
        issues.append(f"文字数が多すぎます（{char_count}文字 / 推奨{MIN_CHARS}〜{MAX_CHARS}文字）")

    is_valid = len(issues) == 0

    return {
        "is_valid": is_valid,
        "chapter_count": chapter_count,
        "sakimura_count": sakimura_count,
        "has_cta": has_cta,
        "char_count": char_count,
        "char_range_ok": MIN_CHARS <= char_count <= MAX_CHARS,
        "issues": issues,
        "summary": "✓ テンプレート準拠" if is_valid else f"⚠ {len(issues)}件の問題あり: " + " / ".join(issues),
    }


@mcp.tool()
def apply_casual_nare(text: str, intensity: str = "standard") -> dict:
    """
    テキストをCASUAL NARE 5.0スタイルに変換するためのプロンプトを生成する。

    Args:
        text: 変換したいテキスト
        intensity: 変換強度 "light" | "standard" | "full"

    Returns:
        prompt (Claudeに渡すプロンプト文字列) と intensity の確認
    """
    intensity = intensity.lower()
    if intensity not in ("light", "standard", "full"):
        intensity = "standard"

    intensity_instructions = {
        "light": (
            "・硬すぎる表現だけ軟らかくする\n"
            "・文章の構造は大きく変えない\n"
            "・タメ口化は最小限"
        ),
        "standard": (
            "・禁止表現を全て削除し推奨表現に置き換える\n"
            "・全体的にタメ口・カジュアルなトーンにする\n"
            "・「だよね」「じゃん」「マジで」などを自然に組み込む\n"
            "・感嘆符（！）は1段落1回まで"
        ),
        "full": (
            "・文章全体をフルリライトしてカジュアル化する\n"
            "・禁止表現を完全排除\n"
            "・推奨表現を積極活用（驚き・共感・行動促進）\n"
            "・Twitterで友達に話しかけるような口調に\n"
            "・感情を前面に出す「やばい」「神すぎる」「鳥肌もの」など\n"
            "・句読点少なめ、体言止め・倒置法で勢いを出す"
        ),
    }

    prompt = f"""以下のテキストをCASUAL NARE 5.0スタイルに変換してください。

【変換強度】{intensity.upper()}

【変換ルール】
{intensity_instructions[intensity]}

【禁止表現（削除すること）】
{', '.join(FORBIDDEN_EXPRESSIONS)}

【推奨表現（積極的に使う）】
{', '.join(RECOMMENDED_EXPRESSIONS[:10])}... など

【変換するテキスト】
{text}

【変換後のテキスト】"""

    return {
        "intensity": intensity,
        "prompt": prompt,
        "note": "このプロンプトをClaudeに渡して変換結果を得てください。",
    }


@mcp.tool()
def generate_author_comment(chapter_title: str, chapter_content: str) -> dict:
    """
    章の内容を元に著者コメント（「{著者名}：」形式）の生成指示文を返す。
    著者名は環境変数 COMMENT_AUTHOR で設定（デフォルト: サキムラ）。

    Args:
        chapter_title: 章タイトル（例: "第3章：行動の質より量"）
        chapter_content: 章の本文（要点・逸話・応用）

    Returns:
        prompt (著者コメント生成用プロンプト)
    """
    prompt = f"""以下の章に対して「{COMMENT_AUTHOR}：」コメントを1段落で書いてください。

【章タイトル】
{chapter_title}

【章の内容（要約）】
{chapter_content}

【{COMMENT_AUTHOR}：コメントのルール】
・必ず「{COMMENT_AUTHOR}：」で始める
・辛口だが論理的なコメントを1段落（100〜150文字程度）
・読者を「あなた」と呼ぶ
・強い断言調（〜です、〜するな、〜だけが武器になる）
・感情論ではなく、本質を突く指摘をする
・CASUAL NARE 5.0スタイル（口語体・タメ口OK）

【{COMMENT_AUTHOR}：コメント】"""

    return {
        "chapter_title": chapter_title,
        "author": COMMENT_AUTHOR,
        "prompt": prompt,
        "note": f"このプロンプトをClaudeに渡して「{COMMENT_AUTHOR}：」コメントを生成してください。",
    }


# ──────────────────────────────────────────────
# Prompts
# ──────────────────────────────────────────────

@mcp.prompt()
def write_ai_success_article(person_name: str, achievement: str) -> str:
    """
    海外AI成功者シリーズの記事をフル生成するプロンプト。

    Args:
        person_name: 主人公の名前（例: "Rowan Cheung"）
        achievement: 実績・数字（例: "月収1,000万円、フォロワー50万人"）
    """
    return f"""以下の条件で「海外AI成功者シリーズ」記事を書いてください。

【主人公】{person_name}
【実績】{achievement}

【記事構造（必須）】
1. フック：「常識が壊れる」系煽り ＋ 上記実績数字を入れる
2. ターゲットの痛み（毎日努力しているのに結果が出ない）
3. 主人公プロフィール：学歴なし・スキルなし・無一文からスタート（フィクションOK）
4. 成功の核心：AIを使った具体的な手法
5. 7章構成（各章に以下を含む）：
   - ■ 第X章：[原則タイトル]
   - 凡人がやりがちなNGパターン
   - 歴史的・有名人の具体的な逸話（固有名詞・日付・数字必須）
   - 読者のビジネスへの具体的な応用
   - {COMMENT_AUTHOR}：[辛口だが論理的な1段落コメント]
6. 結論：知識と実行の溝
7. CTA（以下の固定文をそのまま使う）：

---
これがシビアな現実です。そこで、私はある情報を発信しています。

毎週、AIを使ってビジネスを自動化・収益化するための「実践的な手法」を、このnoteのプロフィールのリンクからメルマガで届けています。

ローワンが実践したような仕組みを、あなた自身のビジネスに転用するための具体的なステップ。抽象的な原則論ではなく、「今週これをやれ」という実行レベルの内容です。

知識コレクターのまま終わるか。
AIを武器に変えて、労働集約型の発信から抜け出すか。

選ぶのはあなたです。

👉 プロフィールのリンクから、メルマガに登録してください。（登録は無料です）

【文体ルール】
- 口語体混じりの日本語
- 強い断言調（〜です、〜するな、〜だけが武器になる）
- 読者を「あなた」と呼ぶ
- 全体3000〜4000文字
- CASUAL NARE 5.0準拠（禁止表現：パラダイムシフト・凌駕・支配的優位性 等は使わない）"""


@mcp.prompt()
def write_chapter(chapter_number: int, principle_title: str, context: str = "") -> str:
    """
    記事の1章分を生成するプロンプト。

    Args:
        chapter_number: 章番号（1〜7）
        principle_title: 原則タイトル（例: "行動の質より量"）
        context: 主人公や記事の文脈（任意）
    """
    context_section = f"\n【記事の文脈】\n{context}\n" if context else ""
    return f"""以下の条件で記事の1章を書いてください。
{context_section}
【章番号】第{chapter_number}章
【原則タイトル】{principle_title}

【この章に必ず含める要素】
1. ■ 第{chapter_number}章：{principle_title}（見出し）
2. 凡人がやりがちなNGパターン（具体的に）
3. 歴史的・有名人の具体的な逸話（固有名詞・日付・数字必須）
4. 読者のビジネスへの具体的な応用
5. {COMMENT_AUTHOR}：で始まる辛口だが論理的な1段落コメント

【文体】
- 口語体混じりの日本語
- 強い断言調
- 読者を「あなた」と呼ぶ
- この章の文字数：400〜600文字"""


@mcp.prompt()
def tone_check_review(text: str) -> str:
    """
    テキストのCASUAL NARE 5.0トーン準拠度をレビューするプロンプト。

    Args:
        text: レビューしたい日本語テキスト
    """
    return f"""以下のテキストをCASUAL NARE 5.0スタイルの観点でレビューしてください。

【レビュー観点】
1. 禁止表現チェック（パラダイムシフト・支配的優位性・凌駕・〜と考えられます 等）
2. 上から目線チェック（〜せよ・〜すべき・愚かな 等）
3. カジュアル度チェック（タメ口・共感表現の使用状況）
4. 感嘆符の使用頻度（1段落1回まで）
5. 具体性チェック（抽象的 vs 具体的な数字・事例）

【出力形式】
- 各観点をA/B/C/D評価で
- 改善が必要な箇所を引用して指摘
- 具体的な修正案を提示

【レビュー対象テキスト】
{text}"""


# ──────────────────────────────────────────────
# Entrypoint
# ──────────────────────────────────────────────

def main():
    mcp.run()


if __name__ == "__main__":
    main()
