#!/usr/bin/env python3
"""将仓库 Markdown 同步到 docs/，供 MkDocs / GitHub Pages 构建。

导航策略（分层，避免侧栏一次铺开）：
1. 顶栏 Tab = 七大模块
2. 模块页 = 有序系列列表（自上而下即阅读顺序）
3. 系列页 = 系列总览 Feed + 篇章横条跳转各篇（无左侧主侧栏）
4. 有子目录的系列（如 ART）再展开一层子模块
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_policy import (  # noqa: E402
    ASSET_SUFFIXES,
    META_HUB_PAGES,
    MODULE_BLURBS,
    MODULE_SERIES_ORDER,
    MODULE_TITLES,
    PUBLIC_MODULES,
    PUBLIC_ROOT_FILES,
    SERIES_NAV_TITLES,
    TOP_NAV_GROUPS,
    is_excluded_path,
    is_meta_file,
)
from preamble_transform import (  # noqa: E402
    audit_docs_for_preamble,
    should_strip_module,
    strip_author_preamble,
)
from feed_cards import (  # noqa: E402
    ArticleListItem,
    FeedCard,
    article_item_from_markdown,
    extract_index_from_filename,
    get_title_from_markdown,
    landing_frontmatter,
    render_article_list,
    render_feed_grid,
    render_page_hero,
    series_media_slug,
    to_site_href,
)
from public_readme import build_public_readme  # noqa: E402

REPO_ROOT = _SCRIPTS.parent.parent  # 适配阶段 3 移到 00-Meta/scripts/（原 _SCRIPTS.parent 是仓库根）
DOCS_DIR = REPO_ROOT / "docs"
DOCS_STAGING = REPO_ROOT / "docs._build"
DOCS_OLD = REPO_ROOT / "docs._old"

# 跨模块累计：文首作者前言剥离数（供 main 打印）
_PREAMBLE_STRIPPED = 0

MODULE_DIRS = PUBLIC_MODULES
ROOT_FILES = [(name, name) for name in PUBLIC_ROOT_FILES]

NAV_SKIP_DIR_NAMES = {
    "bridge",
    "appendix",
    "appendices",
    "assets",
    "images",
    "img",
    "scripts",
    "web",
    "overrides",
    "_archive",
    "_studio",
}


def is_excluded(rel: Path) -> bool:
    return is_excluded_path(rel)


def should_copy(path: Path) -> bool:
    if path.is_dir():
        return False
    suffix = path.suffix.lower()
    return suffix == ".md" or suffix in ASSET_SUFFIXES


def natural_key(name: str) -> tuple:
    stem = Path(name).stem
    m = re.match(r"^(\d+)", stem)
    if m:
        return (0, int(m.group(1)), stem.lower())
    if stem.lower().startswith("readme"):
        return (-1, 0, stem.lower())
    m = re.match(r"^[A-Za-z]+(\d+)", stem)
    if m:
        return (0, int(m.group(1)), stem.lower())
    return (1, 0, stem.lower())


def _count_articles_in_series(series_dir: Path) -> int:
    """统计 series 下的文章数（含子目录的 md，不含 README/index）。"""
    total = 0
    for p in series_dir.rglob("*.md"):
        name = p.name.lower()
        if name.startswith("readme") or name == "index.md":
            continue
        total += 1
    return total


def yaml_quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def write_pages_file(
    dir_path: Path,
    nav_entries: list[tuple[str, str]],
    collapse: bool = False,
) -> None:
    if not nav_entries and not collapse:
        return
    lines: list[str] = []
    if collapse:
        lines.append("collapse: true")
    if nav_entries:
        lines.append("nav:")
        for title, target in nav_entries:
            lines.append(f"  - {yaml_quote(title)}: {target}")
    (dir_path / ".pages").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def write_root_pages(
    docs_root: Path,
    *,
    groups: list[tuple[str, list[tuple[str, str]]]] = TOP_NAV_GROUPS,
) -> None:
    """顶栏：首页 / 总目录 / 意图分组（查问题·学机制·性能与治理）。"""
    lines = [
        "nav:",
        f'  - {yaml_quote("首页")}: index.md',
        f'  - {yaml_quote("总目录")}: 文章总目录.md',
    ]
    for group_title, children in groups:
        existing = [(title, mod) for title, mod in children if (docs_root / mod).is_dir()]
        if not existing:
            continue
        lines.append(f"  - {yaml_quote(group_title)}:")
        for title, mod in existing:
            lines.append(f"      - {yaml_quote(title)}: {mod}")
    (docs_root / ".pages").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _pick_readme(dir_path: Path) -> Path | None:
    series = sorted(
        [
            p
            for p in dir_path.glob("README*.md")
            if "系列" in p.name or "Series" in p.name
        ],
        key=lambda p: p.name.lower(),
    )
    if series:
        return series[0]
    for candidate in ("README.md", "readme.md"):
        p = dir_path / candidate
        if p.is_file():
            return p
    readmes = list(dir_path.glob("README*.md")) + list(dir_path.glob("readme*.md"))
    return readmes[0] if readmes else None


def _dir_has_content(dir_path: Path) -> bool:
    """目录下是否有可读 Markdown（含嵌套）。"""
    return any(p.suffix.lower() == ".md" for p in dir_path.rglob("*.md"))


def _short_title(module: str | None, dirname: str, dir_path: Path | None = None) -> str:
    if module and dirname in SERIES_NAV_TITLES.get(module, {}):
        return SERIES_NAV_TITLES[module][dirname]
    # 子模块：优先用编号前缀后的短名
    m = re.match(r"^(\d+)[-_](.+)$", dirname)
    if m:
        return m.group(2).replace("_", " ")
    if dir_path is not None:
        readme = _pick_readme(dir_path)
        if readme:
            title = get_title_from_markdown(
                readme.read_text(encoding="utf-8", errors="replace"),
                dirname,
            )
            # 去掉常见冗长前缀
            title = re.sub(r"^面向稳定性的\s*", "", title)
            title = re.sub(r"（共\s*\d+\s*篇）$", "", title)
            title = re.sub(r"\(共\s*\d+\s*篇\)$", "", title)
            title = re.sub(r"\s*—\s*系列总览$", "", title)
            title = re.sub(r"系列文章$", "", title)
            title = title.strip(" ：:")
            if 0 < len(title) <= 24:
                return title
    return dirname.replace("_", " ")


def sort_subdirs(parent: Path, subdirs: list[Path]) -> list[Path]:
    try:
        rel = parent.relative_to(DOCS_DIR)
        module = rel.parts[0] if rel.parts else parent.name
    except ValueError:
        module = parent.name
    preferred = MODULE_SERIES_ORDER.get(module, [])
    rank = {name: i for i, name in enumerate(preferred)}

    def key(p: Path) -> tuple:
        if p.name in rank:
            return (0, rank[p.name])
        return (1,) + natural_key(p.name)

    return sorted(subdirs, key=key)


def _list_nav_subdirs(dir_path: Path) -> list[Path]:
    return sort_subdirs(
        dir_path,
        [
            p
            for p in dir_path.iterdir()
            if p.is_dir()
            and not p.name.startswith(".")
            and p.name.lower() not in NAV_SKIP_DIR_NAMES
            and _dir_has_content(p)
        ],
    )


def _module_name_for(dir_path: Path) -> str | None:
    try:
        rel = dir_path.relative_to(DOCS_DIR)
        return rel.parts[0] if rel.parts else None
    except ValueError:
        return None


def _series_blurb(series_dir: Path) -> str:
    readme = _pick_readme(series_dir)
    if not readme:
        return "打开系列总览，按篇章表阅读"
    text = readme.read_text(encoding="utf-8", errors="replace")
    candidates: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|") or s.startswith("---"):
            continue
        if s.startswith("```") or s.startswith("!!!") or s.startswith("- [") or s.startswith("* ["):
            continue
        # 引用块可作简介
        if s.startswith(">"):
            s = s.lstrip("> ").strip()
        s = re.sub(r"\*+", "", s)
        s = re.sub(r"`+", "", s)
        if len(s) < 18 or s.endswith(("：", ":", "、")):
            continue
        if any(k in s for k in ("目录", "TODO", "写作", "基线：", "源码基线")):
            continue
        candidates.append(s)
        if len(candidates) >= 3:
            break
    if not candidates:
        return "打开系列总览，按篇章表阅读"
    s = candidates[0]
    if len(s) > 48:
        s = s[:46] + "…"
    return s


def _module_stats(mod_dir: Path, subdirs: list[Path]) -> tuple[int, int]:
    """(series 数, 总文章数)。含卷根直挂篇章（如卷 7）。"""
    series_count = len(subdirs)
    article_count = sum(_count_articles_in_series(sub) for sub in subdirs)
    root_articles = _article_files(mod_dir, include_guides=False)
    article_count += len(root_articles)
    if not subdirs and root_articles:
        series_count = 1
    return series_count, article_count


def _series_list_items(
    module: str,
    target_dir: Path,
    *,
    link_prefix: str = "",
) -> list[ArticleListItem]:
    """卷 / 子分类落地页：有序系列列表（自上而下即阅读顺序）。"""
    items: list[ArticleListItem] = []
    for sub in _list_nav_subdirs(target_dir):
        short = _short_title(module, sub.name, sub)
        items.append(
            ArticleListItem(
                href=to_site_href(f"{link_prefix}{sub.name}/"),
                title=short,
                index=extract_index_from_filename(sub.name),
            )
        )
    # 卷根直挂篇章（卷 7 面试串讲无章目录）
    for fname in _article_files(target_dir, include_guides=False):
        path = target_dir / fname
        items.append(
            article_item_from_markdown(
                path,
                href=to_site_href(f"{link_prefix}{fname}"),
                repo_root=REPO_ROOT,
            )
        )
    # *.html 的站内入口由 ensure_html_map_shells() 生成 Markdown 壳页，
    # 再经上面 _article_files 收录；此处不再挂裸 .html 链接。
    return items


_COMPANION_HTML_TITLES: dict[str, str] = {
    "cgroup-oomadj-cpu-io-map.html": "cgroup × oom_adj × CPU × IO 调度组串联图",
    "binder-architecture-map.html": "Binder 分层架构图（类名/结构体）",
    "io-architecture-map.html": "IO 分层架构图（类名/结构体）",
    "memory-architecture-map.html": "内存蓝图（四账本会合）",
    "ams-components-map.html": "AMS 能力地图（控制平面）",
    "wms-components-map.html": "WMS 能力地图（显示控制平面）",
    "input-components-map.html": "Input 能力地图（输入控制平面）",
    "ams-wms-input-architecture-map.html": "AMS × WMS × Input 分层架构图",
    "activity-capability-map.html": "Activity 能力地图",
    "service-capability-map.html": "Service 能力地图",
    "broadcast-capability-map-v2.html": "Broadcast 能力地图 v2",
    "provider-capability-map.html": "ContentProvider 能力地图",
    "ai-agent-architecture-map.html": "AI Agent 能力地图（跨域专题）",
}

_HTML_SHELL_MARKER = "generator: prepare_web_docs.html_shell"


def _companion_html_title(path: Path) -> str:
    if path.name in _COMPANION_HTML_TITLES:
        return _COMPANION_HTML_TITLES[path.name]
    # 尝试读 <title>
    try:
        head = path.read_text(encoding="utf-8", errors="ignore")[:4000]
    except OSError:
        head = ""
    m = re.search(r"<title[^>]*>([^<]+)</title>", head, flags=re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    return path.stem.replace("-", " ").replace("_", " ")


def _html_has_embedding_shell(html_path: Path) -> bool:
    """同目录是否已有 Markdown 引用/嵌入该 HTML（手写 08/09 或自动壳页）。"""
    html_name = html_path.name
    for md in html_path.parent.glob("*.md"):
        if md.name.lower() in {"index.md"} or md.name.lower().startswith("readme"):
            continue
        try:
            text = md.read_text(encoding="utf-8")
        except OSError:
            continue
        if html_name in text:
            return True
    return False


def _auto_html_shell_path(html_path: Path) -> Path:
    return html_path.parent / f"map-{html_path.stem}.md"


def _render_html_map_shell(html_path: Path, title: str) -> str:
    """生成可进 MkDocs 导航的 iframe 壳页（use_directory_urls 下 src 用 ../）。"""
    name = html_path.name
    safe_title = title.replace("\n", " ").strip()
    return (
        "---\n"
        f"title: {safe_title}\n"
        f"{_HTML_SHELL_MARKER}\n"
        "hide:\n"
        "  - toc\n"
        "---\n\n"
        f"# {safe_title}\n\n"
        "同目录交互 HTML 的站内嵌入页（由 `prepare_web_docs` 自动生成）。\n\n"
        f"[全屏打开交互图]({name}){{ target=_blank }}\n\n"
        '<div class="jk-html-map" markdown="0">\n'
        f'<iframe src="../{name}" title="{safe_title}" loading="lazy"></iframe>\n'
        "</div>\n\n"
        f"静态资源：同目录 [`{name}`]({name})。\n"
    )


def ensure_html_map_shells(docs_root: Path) -> int:
    """为 docs 内各公开卷同目录 *.html 补齐 Markdown iframe 壳页。

    - 已有手写壳页（正文含该 .html 文件名）→ 跳过
    - 已有自动壳页（含 generator 标记）→ 刷新内容
    - 否则新建 map-<stem>.md
    """
    created_or_updated = 0
    for mod in MODULE_DIRS:
        mod_dir = docs_root / mod
        if not mod_dir.is_dir():
            continue
        for html_path in sorted(mod_dir.rglob("*.html")):
            if not html_path.is_file():
                continue
            shell = _auto_html_shell_path(html_path)
            title = _companion_html_title(html_path)
            if _html_has_embedding_shell(html_path):
                # 若自动壳页存在且仍是唯一引用源之外的手写页已覆盖，则不动；
                # 若仅自动壳页引用，下面仍可刷新自动壳页。
                others = [
                    p
                    for p in html_path.parent.glob("*.md")
                    if p.resolve() != shell.resolve()
                    and p.name.lower() not in {"index.md"}
                    and not p.name.lower().startswith("readme")
                ]
                hand = False
                for md in others:
                    try:
                        t = md.read_text(encoding="utf-8")
                    except OSError:
                        continue
                    if html_path.name in t and _HTML_SHELL_MARKER not in t:
                        hand = True
                        break
                if hand:
                    # 手写壳存在时，删掉可能残留的自动壳，避免 nav 双入口
                    if shell.is_file():
                        try:
                            old = shell.read_text(encoding="utf-8")
                        except OSError:
                            old = ""
                        if _HTML_SHELL_MARKER in old:
                            shell.unlink(missing_ok=True)
                            created_or_updated += 1
                    continue

            body = _render_html_map_shell(html_path, title)
            if shell.is_file():
                try:
                    prev = shell.read_text(encoding="utf-8")
                except OSError:
                    prev = ""
                if _HTML_SHELL_MARKER not in prev and html_path.name in prev:
                    # 非自动、已嵌入 → 视为手写，跳过
                    continue
                if prev == body:
                    continue
            shell.write_text(body, encoding="utf-8", newline="\n")
            created_or_updated += 1
    return created_or_updated


def _article_list_items(dir_path: Path) -> list[ArticleListItem]:
    items: list[ArticleListItem] = []
    for fname in _article_files(dir_path):
        path = dir_path / fname
        items.append(
            article_item_from_markdown(
                path,
                href=to_site_href(fname),
                repo_root=REPO_ROOT,
            )
        )
    return items


def build_meta_module_index(module: str, mod_dir: Path) -> str:
    """00-Meta 读者导航 hub：学习路线 / 阅读指南 / JD / 缺口 / Reference。"""
    title = "稳定性架构师知识库导航"
    blurb = MODULE_BLURBS.get(module, "")
    hero = render_page_hero(
        title,
        blurb or "学习路线 · 阅读指南 · JD 对位 · 缺口一览 · Reference 索引",
        chips=["AOSP 17 + K 6.18", "Phase 0→6", "13 维 JD 对位"],
    )
    cards: list[FeedCard] = []
    for label, filename in META_HUB_PAGES:
        if not (mod_dir / filename).is_file():
            continue
        cards.append(
            FeedCard(
                href=to_site_href(filename),
                title=label,
                media_module=module,
                media_color=series_media_slug(filename),
                media_text=label,
                variant="series",
            )
        )
    ref_dir = mod_dir / "Reference"
    if ref_dir.is_dir():
        cards.append(
            FeedCard(
                href=to_site_href("Reference/"),
                title="Reference 索引",
                media_module=module,
                media_color=series_media_slug("Reference"),
                media_text="Reference",
                variant="series",
            )
        )
    footer = '\n<p class="jk-foot">返回 <a href="../">站点首页</a>。</p>\n'
    return landing_frontmatter(title) + hero + render_feed_grid(cards) + footer



def _find_html_embedding_shell(html_path: Path) -> Path | None:
    """同目录优先返回「以该 HTML 为主 iframe」的手写壳页，其次自动 map-<stem>.md。

    仅认 iframe src（避免互通导航里提到别的 *.html 被误匹配到同一壳页）。
    """
    html_name = html_path.name
    auto = _auto_html_shell_path(html_path)
    iframe_needles = (
        f'src="../{html_name}"',
        f"src=\"../{html_name}\"",
        f'src="{html_name}"',
        f"src=\"{html_name}\"",
    )

    def embeds_as_iframe(body: str) -> bool:
        return any(n in body for n in iframe_needles)

    handwritten: list[Path] = []
    for md in html_path.parent.glob("*.md"):
        if md.name.lower() in {"index.md"} or md.name.lower().startswith("readme"):
            continue
        if md.resolve() == auto.resolve():
            continue
        try:
            body = md.read_text(encoding="utf-8")
        except OSError:
            continue
        if embeds_as_iframe(body):
            handwritten.append(md)
    if handwritten:
        return sorted(handwritten, key=lambda p: natural_key(p.name))[0]
    if auto.is_file():
        try:
            body = auto.read_text(encoding="utf-8")
        except OSError:
            body = ""
        if embeds_as_iframe(body) or (_HTML_SHELL_MARKER in body and html_name in body):
            return auto
    return None


def _html_map_list_items(
    mod_dir: Path,
    *,
    link_prefix: str = "",
) -> list[ArticleListItem]:
    """卷内全部 *.html 交互图 → 站内壳页（或直链 HTML）列表。"""
    items: list[ArticleListItem] = []
    for html_path in sorted(mod_dir.glob("*.html"), key=lambda p: natural_key(p.name)):
        if not html_path.is_file():
            continue
        title = _companion_html_title(html_path)
        shell = _find_html_embedding_shell(html_path)
        target = shell.name if shell is not None else html_path.name
        items.append(
            ArticleListItem(
                href=to_site_href(f"{link_prefix}{target}"),
                title=title,
                label="地图",
                summary=html_path.name,
            )
        )
    return items


def build_module_index(module: str, mod_dir: Path) -> str:
    """生成 module 落地页（有序系列列表，自上而下即阅读顺序）。"""
    if module == "00-Meta":
        return build_meta_module_index(module, mod_dir)
    title = MODULE_TITLES.get(module, module)
    blurb = MODULE_BLURBS.get(module, "")
    subdirs = _list_nav_subdirs(mod_dir)
    series_count, article_count = _module_stats(mod_dir, subdirs)

    lead_parts: list[str] = []
    if blurb:
        lead_parts.append(blurb)
    html_count = len(list(mod_dir.glob("*.html")))
    if series_count:
        lead_parts.append(
            f"本模块共 {series_count} 个系列、约 {article_count} 篇文章。按顺序阅读。"
        )
    if html_count:
        lead_parts.append(f"含 {html_count} 张交互 HTML 地图（见下方专区）。")
    lead = " · ".join(lead_parts)

    hero = render_page_hero(title, lead)
    items = _series_list_items(module, mod_dir)
    if not items:
        readme = _pick_readme(mod_dir)
        if readme:
            items.append(
                ArticleListItem(
                    href=to_site_href(readme.name),
                    title="本系列",
                    index="01",
                )
            )

    html_items = _html_map_list_items(mod_dir)

    body_parts: list[str] = []
    if html_items:
        body_parts.append("## 交互 HTML 地图\n\n")
        body_parts.append(
            '<p markdown="0">本卷全部交互图入口（站内 iframe 壳页；点进后可全屏打开原 HTML）。'
            f"共 <strong>{len(html_items)}</strong> 张。</p>\n\n"
        )
        body_parts.append(
            render_article_list(html_items, aria_label="交互 HTML 地图")
        )
    if items:
        if html_items:
            body_parts.append("## 全部篇章\n\n")
        body_parts.append(render_article_list(items, aria_label="本卷系列"))
    if not body_parts:
        body_parts.append(
            '<p class="jk-article-list__empty">本卷尚未收录系列。</p>\n\n'
        )
    body = "".join(body_parts)

    footer = '\n<p class="jk-foot">返回 <a href="../">站点首页</a>。</p>\n'
    return landing_frontmatter(title) + hero + body + footer


def build_subcategory_index(module: str, sub_dir: Path) -> str:
    """生成子分类落地页（有序系列列表）。"""
    short = _short_title(module, sub_dir.name, sub_dir)
    subdirs = _list_nav_subdirs(sub_dir)
    series_count, article_count = _module_stats(sub_dir, subdirs)
    module_title = MODULE_TITLES.get(module, module)

    lead = ""
    if series_count:
        lead = (
            f"本层共 {series_count} 个系列、约 {article_count} 篇文章。按顺序阅读。"
        )

    hero = render_page_hero(short, lead)
    items = _series_list_items(module, sub_dir)
    if items:
        body = render_article_list(items, aria_label="本层系列")
    else:
        body = '<p class="jk-article-list__empty">本层尚未收录系列。</p>\n\n'
    try:
        rel = sub_dir.relative_to(DOCS_DIR)
        if len(rel.parts) > 2:
            parent = sub_dir.parent
            back_label = _short_title(module, parent.name, parent)
        else:
            back_label = f"{module_title} 模块总览"
    except ValueError:
        back_label = f"{module_title} 模块总览"
    footer = f'\n<p class="jk-foot">返回 <a href="../">{back_label}</a>。</p>\n'
    return landing_frontmatter(short) + hero + body + footer


def build_series_landing_index(module: str | None, dir_path: Path) -> str:
    """系列总览 landing 页：Hero + 有序篇章列表（leaf series）。"""
    short = _short_title(module, dir_path.name, dir_path)
    blurb = _series_blurb(dir_path)
    hero = render_page_hero(short, blurb or "本系列篇章如下。按顺序阅读。")
    items = _article_list_items(dir_path)
    if items:
        body = render_article_list(items)
    else:
        body = '<p class="jk-article-list__empty">该系列尚未收录文章。</p>\n\n'
    return landing_frontmatter(short) + hero + body


def _nav_entry_for_child(module: str, child: Path) -> tuple[str, str]:
    """子目录导航项：始终挂目录名，由子级 .pages 承接。"""
    label = _short_title(module, child.name, child)
    return label, child.name


def ensure_subcategory_landing_pages(mod_dir: Path, module: str) -> None:
    """为含嵌套系列的子分类生成 index.md + .pages（任意深度，如 Runtime/ART）。"""
    for sub in _list_nav_subdirs(mod_dir):
        nested = _list_nav_subdirs(sub)
        if not nested:
            continue
        index_path = sub / "index.md"
        index_path.write_text(
            build_subcategory_index(module, sub),
            encoding="utf-8",
        )
        nav: list[tuple[str, str]] = [("本层总览", "index.md")]
        for series in nested:
            nav.append(_nav_entry_for_child(module, series))
        write_pages_file(sub, nav, collapse=True)
        ensure_subcategory_landing_pages(sub, module)


def _is_series_guide(filename: str) -> bool:
    """系列导读 / 总览：进落地页列表，但不塞进叶子侧栏（避免 00- 噪音）。"""
    stem = Path(filename).stem
    if stem.startswith("00-"):
        return True
    return "系列导读" in stem or stem.endswith("导读")


def _article_files(dir_path: Path, *, include_guides: bool = True) -> list[str]:
    """目录内可作为篇章的 md（排除 README / index）。"""
    files = []
    for p in dir_path.iterdir():
        if not p.is_file() or p.suffix.lower() != ".md":
            continue
        name = p.name
        if name.lower().startswith("readme") or name.lower() == "index.md":
            continue
        if not include_guides and _is_series_guide(name):
            continue
        files.append(name)
    return sorted(files, key=natural_key)


def _article_nav_label(path: Path) -> str:
    """侧栏 / 篇章横条用的短标题（以文件名为准）。"""
    content = path.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    title = get_title_from_markdown(content, path.name)
    if _is_series_guide(path.name):
        short = re.sub(r"^00[-_.\s、]+", "", title).strip()
        short = re.sub(r"(系列)?导读$", "", short).strip(" ·-_")
        if len(short) > 28:
            short = short[:26] + "…"
        return f"导读 · {short}" if short else "导读"
    idx = extract_index_from_filename(path.name)
    if idx:
        short = title.strip()
        if len(short) > 42:
            short = short[:40] + "…"
        return f"{idx} · {short}" if short else path.stem
    if len(title) > 46:
        return title[:44] + "…"
    return title


def _series_nav_entries(dir_path: Path) -> list[tuple[str, str]]:
    """叶子系列 nav：系列总览 + 正文篇章（导读不进侧栏，从落地页进入）。"""
    nav: list[tuple[str, str]] = [("系列总览", "index.md")]
    for fname in _article_files(dir_path, include_guides=False):
        nav.append((_article_nav_label(dir_path / fname), fname))
    return nav


def remove_not_in_nav(path: Path) -> None:
    """去掉 front matter 中的 not_in_nav（系列篇章应出现在 nav 树）。"""
    text = path.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    if not text.lstrip().startswith("---"):
        return
    parts = text.split("---", 2)
    if len(parts) < 3:
        return
    fm = parts[1]
    if not re.search(r"(?m)^\s*not_in_nav\s*:", fm):
        return
    new_fm = re.sub(r"(?m)^\s*not_in_nav\s*:\s*true\s*\n?", "", fm)
    path.write_text(
        f"---{new_fm}---{parts[2]}",
        encoding="utf-8",
        newline="\n",
    )


def ensure_not_in_nav(path: Path) -> None:
    """标记单篇不进侧栏（仍构建，从系列总览 Feed 进入）。"""
    text = path.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    if text.lstrip().startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            if re.search(r"(?m)^\s*not_in_nav\s*:", fm):
                # 仍清理正文残留 BOM
                cleaned = f"---{fm}---{parts[2]}"
                if cleaned != text:
                    path.write_text(cleaned, encoding="utf-8", newline="\n")
                return
            new_fm = fm.rstrip("\n") + "\nnot_in_nav: true\n"
            path.write_text(
                f"---{new_fm}---{parts[2]}",
                encoding="utf-8",
                newline="\n",
            )
            return
    path.write_text(
        "---\nnot_in_nav: true\n---\n\n" + text,
        encoding="utf-8",
        newline="\n",
    )


def mark_series_articles_not_in_nav(series_dir: Path) -> int:
    """叶子系列内除 index/README 外的 md 全部 not_in_nav。"""
    n = 0
    for p in series_dir.iterdir():
        if not p.is_file() or p.suffix.lower() != ".md":
            continue
        name = p.name.lower()
        if name == "index.md" or name.startswith("readme"):
            continue
        ensure_not_in_nav(p)
        n += 1
    return n


def _ensure_series_overview(dir_path: Path, module: str | None) -> str:
    """保证系列有总览页；生成 Feed 式 index.md，.pages 列出各篇章。"""
    index_path = dir_path / "index.md"
    index_path.write_text(
        build_series_landing_index(module, dir_path),
        encoding="utf-8",
    )
    write_pages_file(dir_path, _series_nav_entries(dir_path), collapse=True)
    for fname in _article_files(dir_path):
        remove_not_in_nav(dir_path / fname)
    return "index.md"


def generate_meta_module_pages(mod_dir: Path) -> None:
    """00-Meta：侧栏挂读者导航页 + 子系列（叶子系列直链 index）。"""
    nav: list[tuple[str, str]] = [("导航总览", "index.md")]
    for label, filename in META_HUB_PAGES:
        if (mod_dir / filename).is_file():
            nav.append((label, filename))
    for sub in _list_nav_subdirs(mod_dir):
        nav.append(_nav_entry_for_child("00-Meta", sub))
    write_pages_file(mod_dir, nav, collapse=True)


def generate_module_pages(mod_dir: Path, module: str) -> None:
    """module 层 .pages：本模块总览（卡片式 index.md） + 子分类列表。

    叶子系列的 .pages 由 `_ensure_series_overview` 写入（系列总览 + 各篇章），
    篇章横条从 nav 树读取兄弟链接。
    """
    if module == "00-Meta":
        generate_meta_module_pages(mod_dir)
        return

    nav: list[tuple[str, str]] = []

    # 1) 模块总览：强制 index.md（卡片式落地页）
    if (mod_dir / "index.md").is_file():
        nav.append(("本模块总览", "index.md"))

    # 2) 子分类（按 MODULE_SERIES_ORDER 排序；叶子系列直链 index）
    subdirs = _list_nav_subdirs(mod_dir)
    for sub in subdirs:
        nav.append(_nav_entry_for_child(module, sub))

    # 3) 卷根直挂篇章（如卷 7：01–07.md，无章子目录）
    for fname in _article_files(mod_dir, include_guides=False):
        nav.append((_article_nav_label(mod_dir / fname), fname))

    write_pages_file(mod_dir, nav, collapse=True)


def generate_pages_tree(docs_root: Path) -> None:
    """导航策略：

    1. 顶层 .pages：首页 / 总目录 / 查问题 / 学机制 / 性能与治理（意图分组）
    2. 同目录 *.html → 自动补 Markdown iframe 壳页（ensure_html_map_shells）
    3. module 层强制生成 index.md（有序系列列表落地页）
    4. module 层 .pages：「本模块总览」指向 index.md + 子分类列表
    5. 叶子系列 .pages：系列总览 + 各篇章；Feed 总览页保留
    """
    n_shells = ensure_html_map_shells(docs_root)
    if n_shells:
        print(f"  html map shells created/updated: {n_shells}")
    for mod in MODULE_DIRS:
        mod_dir = docs_root / mod
        if not mod_dir.is_dir():
            continue
        # 强制生成 index.md（有序列表）—— 覆盖可能存在的手写 README 索引
        (mod_dir / "index.md").write_text(
            build_module_index(mod, mod_dir),
            encoding="utf-8",
        )
        generate_module_pages(mod_dir, mod)
        ensure_subcategory_landing_pages(mod_dir, mod)
    # 作者页由 00-Meta/web/about/ 拷贝；不进顶栏 Tab，仅头像 / 页脚入口
    write_root_pages(docs_root)


def build_public_index() -> str:
    return build_public_readme(REPO_ROOT, docs_dir=DOCS_DIR)


def sanitize_filename(name: str) -> str:
    """把文件名中的特殊字符替换为安全字符（避免 mkdocs 当目录分隔符）。

    - 中文冒号 ： → 连字符 -
    - 其他 URL 不安全字符 → 保持原样
    """
    # 空格也会弄坏 clean URL / 侧栏路径
    return name.replace("：", "-").replace(" ", "-")


def collect_renamed_files(src_root: Path) -> dict[str, str]:
    """收集所有被改名的文件 (旧名 → 新名)，用于修复 docs 内的引用链接。"""
    mapping: dict[str, str] = {}
    for path in src_root.rglob("*"):
        if not path.is_file() or not should_copy(path):
            continue
        new_name = sanitize_filename(path.name)
        if new_name != path.name:
            mapping[path.name] = new_name
    return mapping


def fix_links_in_docs(docs_root: Path, name_map: dict[str, str]) -> int:
    """根据 name_map 修复 docs 内所有 md 的引用链接（](old.md) → ](new.md)）。

    同时处理全角：与半角：变体（源 README 可能用半角冒号引用全角冒号文件名）。
    """
    if not name_map:
        return 0
    # 展开 name_map：每个 old 名生成全角/半角两种变体
    expanded_map: dict[str, str] = {}
    for old, new in name_map.items():
        expanded_map[old] = new
        if "：" in old:
            expanded_map[old.replace("：", ":")] = new
        if ":" in old:
            expanded_map[old.replace(":", "：")] = new
    fixed_files = 0
    # 按名字长度倒序排；含「路径前缀 + 文件名」形态（如 ](../../foo/旧名.md)）
    # 替换串必须用 callable / \g<1>：若用 \1 + new，且 new 以数字开头（如 10-xxx.md），
    # 会拼成 \10 被 re 解析为无效组引用。
    for old, new in sorted(expanded_map.items(), key=lambda kv: -len(kv[0])):
        old_escaped = re.escape(old)
        for pattern, repl in [
            (r"\]\(\.\./" + old_escaped, lambda _m, n=new: "](" + n),
            (r"\]\(\./" + old_escaped, lambda _m, n=new: "](" + n),
            (r"\]\(" + old_escaped, lambda _m, n=new: "](" + n),
            (
                r"(\]\((?:[^)\s#]*/)+)" + old_escaped,
                lambda m, n=new: m.group(1) + n,
            ),
        ]:
            for md in docs_root.rglob("*.md"):
                text = md.read_text(encoding="utf-8", errors="replace")
                if re.search(pattern, text):
                    new_text = re.sub(pattern, repl, text)
                    md.write_text(new_text, encoding="utf-8")
                    fixed_files += 1
    return fixed_files


# 相对目录链接：](../../02-Symptom/S02-JE/) 或带锚点 ](../../foo/#bar)
_DIR_PAGE_LINK_RE = re.compile(
    r"\]\((?!https?://|mailto:|#|/)"
    r"([^)#]+?/)"
    r"((?:#[^)]*)?)\)"
)


def fix_directory_links_for_mkdocs(docs_root: Path) -> int:
    """把相对目录链接改写为 index.md，供 MkDocs 在 use_directory_urls 下正确重写。

    仓库源文件里 ``](../../02-Symptom/S02-JE/)`` 对 GitHub 浏览是对的；但站点启用
    ``use_directory_urls`` 后，页面 URL 多一层目录（``.../JD-匹配矩阵/``），
    未以 ``.md`` 结尾的链接不会被 MkDocs 重写，浏览器会解析成
    ``.../00-Meta/02-Symptom/S02-JE/`` 而 404。指向已生成的 ``index.md`` 后，
    MkDocs 会按源/目标路径算出正确相对 href。
    """
    docs_root = docs_root.resolve()
    files_changed = 0
    for md in docs_root.rglob("*.md"):
        text = md.read_text(encoding="utf-8", errors="replace")
        file_changed = False

        def repl(match: re.Match[str], _md: Path = md) -> str:
            nonlocal file_changed
            rel = match.group(1)
            frag = match.group(2) or ""
            if rel.endswith((".md/", "index.md/")):
                return match.group(0)
            target_dir = (_md.parent / rel).resolve()
            try:
                target_dir.relative_to(docs_root)
            except ValueError:
                return match.group(0)
            if not (target_dir / "index.md").is_file():
                return match.group(0)
            file_changed = True
            return f"]({rel}index.md{frag})"

        new_text = _DIR_PAGE_LINK_RE.sub(repl, text)
        if file_changed and new_text != text:
            md.write_text(new_text, encoding="utf-8", newline="\n")
            files_changed += 1
    return files_changed


def _write_stripped_md(src: Path, dst: Path) -> bool:
    """写入 md；若命中作者前言则剥离。返回是否发生剥离。"""
    global _PREAMBLE_STRIPPED
    raw = src.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    new_text, changed = strip_author_preamble(raw)
    if changed:
        dst.write_text(new_text, encoding="utf-8", newline="\n")
        _PREAMBLE_STRIPPED += 1
        return True
    shutil.copy2(src, dst)
    return False


def _ensure_series_index_md(src_sub: Path, dst_sub: Path) -> None:
    """递归确保 leaf series：Feed 式 index.md + 侧栏只挂系列总览。

    含嵌套子系列的目录（Kernel / Framework 等）由 ensure_subcategory_landing_pages
    生成子分类落地页，此处跳过以免覆盖为空的「暂无篇章」页。
    """
    if not dst_sub.exists():
        return
    if _list_nav_subdirs(dst_sub):
        for sub in src_sub.iterdir():
            if sub.is_dir() and not sub.name.startswith("."):
                _ensure_series_index_md(sub, dst_sub / sub.name)
        return
    module = _module_name_for(dst_sub)
    try:
        _ensure_series_overview(dst_sub, module)
    except OSError:
        pass
    for sub in src_sub.iterdir():
        if sub.is_dir() and not sub.name.startswith("."):
            _ensure_series_index_md(sub, dst_sub / sub.name)


def copy_tree(src: Path, dst: Path) -> int:
    """复制模块树到 docs/；对开启剥离的模块，.md 写入前切除 v4 作者前言。"""
    global _PREAMBLE_STRIPPED
    count = 0
    if not src.is_dir():
        return 0
    module = src.name
    strip = should_strip_module(module)
    for path in src.rglob("*"):
        if not should_copy(path):
            continue
        rel = path.relative_to(REPO_ROOT)
        if is_excluded(rel):
            continue
        # 文件名清洗：避免 mkdocs 把 ： 当作目录分隔符
        new_name = sanitize_filename(path.name)
        target = dst / path.relative_to(src).parent / new_name
        target.parent.mkdir(parents=True, exist_ok=True)
        if strip and path.suffix.lower() == ".md":
            _write_stripped_md(path, target)
        else:
            shutil.copy2(path, target)
        count += 1
    # 阶段 4：递归确保每个有 README.md 的 series 目录都有 index.md
    for sub in src.iterdir():
        if sub.is_dir() and not sub.name.startswith("."):
            _ensure_series_index_md(sub, dst / sub.name)
    return count


def publish_docs_atomically(staging: Path, target: Path) -> None:
    """用 staging 替换 target，避免 watcher 扫到空目录或半成品树。

    顺序：staging → target；旧 target 先改名为 docs._old 再删。
    """
    if DOCS_OLD.exists():
        shutil.rmtree(DOCS_OLD, ignore_errors=True)
    if target.exists():
        try:
            target.rename(DOCS_OLD)
        except OSError:
            shutil.rmtree(target)
    try:
        staging.rename(target)
    except OSError:
        # Windows 偶发 rename 失败：退回拷贝 + 清理 staging
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(staging, target)
        shutil.rmtree(staging, ignore_errors=True)
    if DOCS_OLD.exists():
        shutil.rmtree(DOCS_OLD, ignore_errors=True)


def main() -> int:
    global _PREAMBLE_STRIPPED, DOCS_DIR
    _PREAMBLE_STRIPPED = 0

    live_docs = REPO_ROOT / "docs"
    staging = DOCS_STAGING
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    # 构建期全局指向 staging，使 sort_subdirs / build_public_index 等与输出一致
    prev_docs = DOCS_DIR
    DOCS_DIR = staging
    try:
        # 阶段 3+：收集被改名的文件（避免 mkdocs 把 ： 当目录分隔符）
        name_map = collect_renamed_files(REPO_ROOT)
        if name_map:
            print(f"  sanitized {len(name_map)} filenames: 冒号 → 连字符")

        total = 0
        skipped_meta = 0
        for module in MODULE_DIRS:
            src = REPO_ROOT / module
            if src.is_dir():
                for p in src.rglob("*.md"):
                    if is_meta_file(p.relative_to(REPO_ROOT)):
                        skipped_meta += 1
            n = copy_tree(src, DOCS_DIR / module)
            print(f"  {module}: {n} files")
            total += n

        for src_name, dst_name in ROOT_FILES:
            src = REPO_ROOT / src_name
            if not src.is_file():
                print(f"  skip missing root file: {src_name}", file=sys.stderr)
                continue
            shutil.copy2(src, DOCS_DIR / dst_name)
            total += 1
            print(f"  root: {src_name} -> {dst_name}")

        index = build_public_index()
        (DOCS_DIR / "index.md").write_text(index, encoding="utf-8")
        total += 1
        print("  root: index.md (blog homepage)")

        # 站点静态资源（CSS/JS 等）；主题 overrides 由 mkdocs.yml custom_dir 直指 00-Meta/overrides
        web_src = REPO_ROOT / "00-Meta" / "web"
        if web_src.is_dir():
            for path in web_src.rglob("*"):
                if not path.is_file():
                    continue
                rel = path.relative_to(web_src)
                # 勿把 about/.pages 以外的主题覆盖误拷；web/ 不含 overrides
                dst = DOCS_DIR / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dst)
                total += 1
            print("  00-Meta/web/: assets copied into docs/")

        # 修复 docs 内所有 md 的链接（同步新文件名）
        if name_map:
            n_fixed = fix_links_in_docs(DOCS_DIR, name_map)
            print(f"  fixed links in {n_fixed} files (synced renamed files)")

        generate_pages_tree(DOCS_DIR)
        # 须在 generate_pages_tree 之后：此时系列/子分类 index.md 已齐
        n_dir_links = fix_directory_links_for_mkdocs(DOCS_DIR)
        if n_dir_links:
            print(
                f"  rewrote directory links → index.md in {n_dir_links} files "
                f"(use_directory_urls)"
            )
        print(f"Prepared docs/ with {total} content files; skipped ~{skipped_meta} meta docs")
        if _PREAMBLE_STRIPPED:
            print(
                f"  stripped author preamble from {_PREAMBLE_STRIPPED} pages "
                f"(public site → Activity-style lead)"
            )
        leftovers = audit_docs_for_preamble(DOCS_DIR)
        if leftovers:
            print(
                f"  WARN: {len(leftovers)} docs/ pages still have author preamble near top:",
                file=sys.stderr,
            )
            for p in leftovers[:20]:
                print(f"    - {p}", file=sys.stderr)
            if len(leftovers) > 20:
                print(f"    ... +{len(leftovers) - 20} more", file=sys.stderr)
        print("Generated layered .pages navigation")
    finally:
        DOCS_DIR = prev_docs

    publish_docs_atomically(staging, live_docs)
    print(f"Published staging → {live_docs.name}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
