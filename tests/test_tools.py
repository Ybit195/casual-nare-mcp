"""Tests for casual-nare-mcp tools."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from casual_nare_mcp.server import (
    check_style,
    validate_article_structure,
    apply_casual_nare,
    generate_author_comment,
)


# ──────────────────────────────────────────────
# check_style tests
# ──────────────────────────────────────────────

def test_check_style_clean_text():
    text = "これマジでやばい。知らないと損だよね。試してみて。"
    result = check_style(text)
    assert result["violation_count"] == 0
    assert result["score"] >= 70


def test_check_style_forbidden_expressions():
    text = "パラダイムシフトが起きています。これを凌駕する技術はないと考えられます。"
    result = check_style(text)
    assert result["violation_count"] >= 2
    assert result["score"] < 70


def test_check_style_score_range():
    text = "普通の日本語テキストです。"
    result = check_style(text)
    assert 0 <= result["score"] <= 100


def test_check_style_returns_grade():
    text = "これ知らなかった。まじか。地味にすごい。やばい。神すぎる。"
    result = check_style(text)
    assert result["grade"] in ("S", "A", "B", "C", "D")


# ──────────────────────────────────────────────
# validate_article_structure tests
# ──────────────────────────────────────────────

VALID_ARTICLE = """
■ 第1章：行動量の原則
NGパターン：完璧を求めて動かない。
逸話：スティーブ・ジョブズは1984年に毎日10時間作業した。
応用：あなたのビジネスでも毎日1投稿を続けろ。
サキムラ：行動しないあなたは永遠に変われない。知識だけ溜めても意味がない。

■ 第2章：集中の原則
NGパターン：全部やろうとする。
逸話：イーロン・マスクは2002年に1つのことに集中した。
応用：あなたも1つのチャネルに絞れ。
サキムラ：分散は失敗の母だ。あなたが結果を出せないのは集中できていないからだ。

■ 第3章：継続の原則
NGパターン：3日坊主。
逸話：ウォーレン・バフェットは60年間毎日読書した。
応用：あなたも毎日30分だけ続けろ。
サキムラ：継続できない人間に成功はない。これは厳しい事実だ。

■ 第4章：レバレッジの原則
NGパターン：時間を売る。
逸話：ロックフェラーは1911年に仕組みで稼いだ。
応用：AIを使って仕組みを作れ。
サキムラ：あなたの時間は有限だ。レバレッジなき努力は搾取だ。

■ 第5章：差別化の原則
NGパターン：みんなと同じことをする。
逸話：スティーブ・ジョブズは1997年に独自路線を貫いた。
応用：あなただけの視点を発信しろ。
サキムラ：コモディティになるな。差別化だけが生き残りの道だ。

■ 第6章：スピードの原則
NGパターン：完璧になってから出す。
逸話：Facebookは2004年に「Done is better than perfect」で動いた。
応用：あなたも今日出せ。
サキムラ：遅い完璧より速い不完全が勝つ。これが現実だ。

■ 第7章：学習の原則
NGパターン：やってみず本ばかり読む。
逸話：トーマス・エジソンは1878年に1000回失敗した。
応用：あなたも失敗から学べ。
サキムラ：行動なき学習は娯楽だ。あなたは今すぐ動け。

---
これがシビアな現実です。そこで、私はある情報を発信しています。

毎週、AIを使ってビジネスを自動化・収益化するための「実践的な手法」を、このnoteのプロフィールのリンクからメルマガで届けています。

ローワンが実践したような仕組みを、あなた自身のビジネスに転用するための具体的なステップ。抽象的な原則論ではなく、「今週これをやれ」という実行レベルの内容です。

知識コレクターのまま終わるか。
AIを武器に変えて、労働集約型の発信から抜け出すか。

選ぶのはあなたです。

👉 プロフィールのリンクから、メルマガに登録してください。（登録は無料です）
""" * 2  # 文字数を増やすために2回繰り返す


def test_validate_article_structure_valid():
    result = validate_article_structure(VALID_ARTICLE)
    assert result["chapter_count"] >= 7
    assert result["sakimura_count"] >= 7
    assert result["has_cta"] is True


def test_validate_article_structure_missing_chapters():
    short_text = "■ 第1章：テスト\nサキムラ：コメント\nプロフィールのリンクからメルマガ"
    result = validate_article_structure(short_text)
    assert result["chapter_count"] == 1
    assert not result["is_valid"]
    assert any("章数" in issue for issue in result["issues"])


def test_validate_article_structure_no_cta():
    text = "\n".join([
        f"■ 第{i}章：テスト\nサキムラ：コメント{i}" for i in range(1, 8)
    ]) * 20
    result = validate_article_structure(text)
    assert not result["has_cta"]


# ──────────────────────────────────────────────
# apply_casual_nare tests
# ──────────────────────────────────────────────

def test_apply_casual_nare_returns_prompt():
    result = apply_casual_nare("これは効率化できるシステムです。")
    assert "prompt" in result
    assert "CASUAL NARE" in result["prompt"] or "変換" in result["prompt"]
    assert result["intensity"] == "standard"


def test_apply_casual_nare_intensity_full():
    result = apply_casual_nare("テスト", intensity="full")
    assert result["intensity"] == "full"
    assert "FULL" in result["prompt"]


def test_apply_casual_nare_invalid_intensity_fallback():
    result = apply_casual_nare("テスト", intensity="extreme")
    assert result["intensity"] == "standard"


# ──────────────────────────────────────────────
# generate_author_comment tests
# ──────────────────────────────────────────────

def test_generate_author_comment_returns_prompt():
    result = generate_author_comment(
        chapter_title="第3章：行動の質より量",
        chapter_content="行動量を増やすことで成功に近づく原則。",
    )
    assert "prompt" in result
    assert "：" in result["prompt"]
    assert result["chapter_title"] == "第3章：行動の質より量"
    assert "author" in result


def test_generate_author_comment_uses_env_var(monkeypatch):
    monkeypatch.setenv("COMMENT_AUTHOR", "田中")
    import importlib
    import casual_nare_mcp.server as srv
    importlib.reload(srv)
    result = srv.generate_author_comment(
        chapter_title="第1章：テスト",
        chapter_content="テスト内容",
    )
    assert "田中：" in result["prompt"]
    assert result["author"] == "田中"
