#!/usr/bin/env python3
"""feed_cards 与 series landing 列表渲染断言。"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPTS))

from feed_cards import (  # noqa: E402
    ArticleListItem,
    FeedCard,
    article_item_from_markdown,
    extract_index_from_filename,
    get_title_from_markdown,
    render_article_list,
    render_feed_card,
    series_media_slug,
    title_from_filename,
)
from prepare_web_docs import (  # noqa: E402
    DOCS_DIR,
    build_module_index,
    build_series_landing_index,
    build_subcategory_index,
)

REPO = _SCRIPTS.parent.parent


def _assert(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_extract_index_from_filename() -> None:
    _assert(extract_index_from_filename("01-背景.md") == "01", "numeric prefix")
    _assert(extract_index_from_filename("12-cgroup-v2.md") == "12", "two-digit prefix")
    _assert(extract_index_from_filename("7.1-Init进程启动流程.md") == "7.1", "chapter.section")
    _assert(extract_index_from_filename("A02-Bootloader.md") == "A02", "letter prefix")
    _assert(extract_index_from_filename("overview.md") == "", "no prefix")


def test_title_from_filename_not_h1() -> None:
    _assert(title_from_filename("7.1-Init进程启动流程.md") == "Init进程启动流程", "strip 7.1-")
    _assert(title_from_filename("01-背景.md") == "背景", "strip 01-")
    bogus = (
        "---\n节: 7.1 Init 启动\n---\n\n## 一句话开场\n\n"
        "```bash\n# 1. 看 init 是否卡在 SetupSelinux\n```\n"
        "# 1. 看 init 是否卡在 SetupSelinux\n"
    )
    title = get_title_from_markdown(bogus, "7.1-Init进程启动流程.md")
    _assert(title == "Init进程启动流程", "filename wins over shell comment h1")
    idx = get_title_from_markdown("# 第 7 章　Init\n", "index.md")
    _assert(idx == "第 7 章　Init", "index.md still uses h1")


def test_render_article_list_structure() -> None:
    html = render_article_list(
        [
            ArticleListItem(
                href="01-first/",
                title="First Article",
                index="01",
                summary="Short intro",
                date="Updated Jul 1, 2026",
            ),
            ArticleListItem(
                href="02-second/",
                title="Second Article",
                index="02",
            ),
        ]
    )
    _assert("jk-article-list" in html, "list wrapper")
    _assert("jk-article-list__index" in html, "index chip")
    _assert('href="01-first/"' in html, "article href")
    _assert("First Article" in html, "title")
    _assert("Short intro" in html, "summary meta")
    _assert("jk-feed-grid" not in html, "not feed grid")


def test_article_item_from_markdown() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "03-demo-topic.md"
        path.write_text("# Wrong H1 From Body\n\nThis is a compact summary line.\n", encoding="utf-8")
        item = article_item_from_markdown(path, href="03-demo-topic.md")
    _assert(item.title == "demo-topic", "title from filename not h1")
    _assert(item.index == "03", "index from filename")
    _assert("summary" in item.summary.lower() or "compact" in item.summary.lower(), "summary")


def test_series_landing_uses_list_not_cards() -> None:
    binder = REPO / "03-卷3-核心机制/12-Binder IPC 深度"
    if not binder.is_dir():
        return
    html = build_series_landing_index("03-卷3-核心机制", binder)
    _assert("jk-article-list" in html, "series uses article list")
    _assert("jk-feed-grid" not in html, "series no feed grid")


def test_render_series_feed_card_is_minimal() -> None:
    html = render_feed_card(
        FeedCard(
            href="Activity/",
            title="Activity 系列导读",
            media_module="03-卷3-核心机制",
            media_color="forensics",
            media_text="Activity 系列导读",
            variant="series",
        )
    )
    _assert("jk-feed-card--series" in html, "series modifier class")
    _assert("jk-feed-card__media--forensics" in html, "series uses palette color")
    _assert("Activity 系列导读" in html, "title in media text")
    _assert("jk-feed-label" not in html, "no module label")
    _assert("jk-feed-card__summary" not in html, "no summary")
    _assert("jk-feed-card__date" not in html, "no date")
    _assert("作者角色" not in html, "no author blurb")
    _assert("jk-sr-only" in html, "sr-only title for a11y")


def test_series_media_slug_is_stable_and_varied() -> None:
    a = series_media_slug("Kernel")
    b = series_media_slug("Kernel")
    c = series_media_slug("Framework")
    _assert(a == b, "stable hash for same series")
    _assert(a != c, "different series get different colors")
    _assert(len(a) > 0, "non-empty slug")


def test_module_index_uses_ordered_series_list() -> None:
    mod_dir = REPO / "01-卷1-Android系统基础与平台"
    if not mod_dir.is_dir():
        return
    html = build_module_index("01-卷1-Android系统基础与平台", mod_dir)
    _assert("jk-article-list" in html, "module uses article list")
    _assert("jk-feed-grid" not in html, "module no feed grid")
    _assert("jk-feed-card--series" not in html, "module no series cards")
    _assert("按顺序阅读" in html, "module hero hints reading order")
    _assert("jk-article-list__index" in html, "series index chips")
    _assert("Android 系统全景" in html, "first series title present")


def test_subcategory_index_uses_ordered_list() -> None:
    art = REPO / "03-卷3-核心机制/20-ART 运行时"
    if not art.is_dir():
        return
    html = build_subcategory_index("03-卷3-核心机制", art)
    _assert("jk-article-list" in html, "subcategory uses article list")
    _assert("jk-feed-grid" not in html, "subcategory no feed grid")
    _assert("jk-feed-card--series" not in html, "subcategory no series cards")
    _assert("按顺序阅读" in html, "subcategory hero hints reading order")


def test_render_module_feed_card_is_minimal() -> None:
    html = render_feed_card(
        FeedCard(
            href="03-卷3-核心机制/",
            title="卷 3 机制",
            media_module="03-卷3-核心机制",
            media_text="卷 3 机制",
            variant="module",
        )
    )
    _assert("jk-feed-card--module" in html, "module modifier class")
    _assert("卷 3 机制" in html, "title in media text")
    _assert("jk-feed-label" not in html, "no module label")
    _assert("jk-feed-card__summary" not in html, "no summary")
    _assert("jk-feed-card__date" not in html, "no date")
    _assert("jk-sr-only" in html, "sr-only title for a11y")


def test_render_problem_index_html() -> None:
    from public_readme import render_problem_index  # noqa: E402

    html = render_problem_index()
    _assert("jk-problem-index" in html, "problem index wrapper")
    _assert("| **" not in html, "no raw markdown table")
    _assert(
        "](04-卷4-稳定性症状/31-ANR 深度/" not in html,
        "no raw markdown links",
    )
    _assert(
        'href="04-卷4-稳定性症状/31-ANR 深度/"' in html, "ANR link href"
    )
    _assert("ANR 深度" in html, "ANR link label")
    _assert("按问题进入" in html, "summary text")
    _assert('<details class="jk-collapsible" open' in html, "problem index open by default")


def test_homepage_uses_list_for_latest() -> None:
    from public_readme import build_reader_homepage  # noqa: E402

    html = build_reader_homepage(REPO)
    _assert("jk-article-list--latest" in html, "latest uses article list")
    _assert("最新更新" in html, "latest section title")
    _assert("jk-feed-card__summary" not in html, "homepage no card summaries")
    _assert("Author · JacobKing" not in html, "no author chip")
    _assert("jk-feed-card--module" in html, "module nav cards")
    panorama_start = html.find("jk-panorama")
    hero_start = html.find("jk-page-hero")
    if hero_start < 0:
        hero_start = html.find("稳知库 · Android 稳定性架构师系列")
    modules_start = html.find("模块导览")
    catalog_start = html.find("全站文章目录")
    problem_start = html.find("按问题进入")
    latest_start = html.find("jk-article-list--latest")
    _assert(panorama_start != -1, "book panorama present")
    _assert("全书分层全景" in html, "panorama title")
    _assert("jk-panorama__chip" in html, "panorama chapter chips")
    _assert(
        modules_start != -1 and problem_start != -1 and latest_start != -1,
        "sections present",
    )
    _assert(catalog_start != -1, "catalog section present")
    _assert(
        hero_start != -1
        and hero_start < modules_start < panorama_start < catalog_start < problem_start < latest_start,
        "section order: hero, modules, panorama, catalog, problem, latest",
    )
    modules_slice = html[modules_start:problem_start]
    _assert("jk-feed-grid" in modules_slice, "modules section uses feed grid")
    problem_slice = html[problem_start:latest_start]
    _assert("jk-problem-index" in problem_slice, "problem index section")
    latest_slice = html[latest_start:]
    _assert("jk-feed-grid" not in latest_slice, "latest section no feed grid")
    _assert("jk-article-list--latest" in latest_slice, "latest section uses list")


def test_meta_module_index_has_hub_cards() -> None:
    mod_dir = REPO / "00-Meta"
    if not mod_dir.is_dir():
        return
    html = build_module_index("00-Meta", mod_dir)
    _assert("稳定性架构师知识库导航" in html, "meta hero title")
    _assert("jk-feed-grid" in html, "meta hub uses feed grid")
    _assert('href="学习路线-稳定性架构师/"' in html, "learning path card")
    _assert('href="阅读指南/"' in html, "reading guide card")
    _assert('href="JD匹配矩阵/"' in html, "jd matrix card")
    _assert('href="缺口一览/"' in html, "gap overview card")
    _assert('href="Reference/"' in html, "reference card")


def main() -> int:
    tests = [
        test_extract_index_from_filename,
        test_title_from_filename_not_h1,
        test_render_article_list_structure,
        test_article_item_from_markdown,
        test_render_series_feed_card_is_minimal,
        test_series_media_slug_is_stable_and_varied,
        test_render_module_feed_card_is_minimal,
        test_render_problem_index_html,
        test_homepage_uses_list_for_latest,
        test_series_landing_uses_list_not_cards,
        test_module_index_uses_ordered_series_list,
        test_subcategory_index_uses_ordered_list,
        test_meta_module_index_has_hub_cards,
    ]
    for fn in tests:
        fn()
        print(f"ok {fn.__name__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
