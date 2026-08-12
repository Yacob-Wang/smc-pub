#!/usr/bin/env python3
"""站点首页文案（Android Developers News 风格 — Hero + Feed 卡片流）。"""

from __future__ import annotations

import html
from pathlib import Path

from content_policy import PROBLEM_INDEX, PUBLIC_MODULES, is_excluded_path, is_meta_file
from feed_cards import (
    attr_href,
    build_module_feed_cards,
    collect_latest_article_items,
    landing_frontmatter,
    module_media_slug,
    render_article_list,
    render_feed_grid,
    render_page_hero,
    render_promo,
    render_section_title,
    to_site_href,
)

# 全书分层全景：短标签 + 章/篇路径（一眼扫完 7 卷）
# (卷目录, 卷号, 短名, 层角色, 分带[(带名, [(短标签, 相对路径), ...]), ...])
BOOK_PANORAMA: list[tuple[str, str, str, str, list[tuple[str, list[tuple[str, str]]]]]] = [
    (
        "01-卷1-平台基础与启动",
        "1",
        "平台启动",
        "地基 + 上电→桌面",
        [
            (
                "地基",
                [
                    ("1 全景", "01-卷1-平台基础与启动/01-系统全景与 AOSP 17/"),
                    ("2 AOSP", "01-卷1-平台基础与启动/02-AOSP 源码结构与构建系统/"),
                    ("3 HAL", "01-卷1-平台基础与启动/03-硬件抽象层（HAL）与 Treble 架构/"),
                    ("4 Kernel", "01-卷1-平台基础与启动/04-Linux Kernel 基础（Android 视角）/"),
                    ("5 安全", "01-卷1-平台基础与启动/05-安全基础（SELinux · AVB）/"),
                ],
            ),
            (
                "启动链",
                [
                    ("6 Bootloader", "01-卷1-平台基础与启动/06-Bootloader 到 Kernel/"),
                    ("7 Init", "01-卷1-平台基础与启动/07-Init 进程与 init.rc/"),
                    ("8 Zygote", "01-卷1-平台基础与启动/08-Zygote 与 ART 启动/"),
                    ("9 SystemServer", "01-卷1-平台基础与启动/09-SystemServer 启动/"),
                    ("10 首帧", "01-卷1-平台基础与启动/10-应用启动与首帧/"),
                    ("11 开机性能", "01-卷1-平台基础与启动/11-系统启动性能专项/"),
                ],
            ),
        ],
    ),
    (
        "02-卷2-核心机制",
        "2",
        "核心机制",
        "机制字典 · 按需查阅",
        [
            (
                "底座",
                [
                    ("12 Binder", "02-卷2-核心机制/12-Binder IPC 深度/"),
                    ("13 进程", "02-卷2-核心机制/13-进程与生命周期/"),
                    ("14 线程", "02-卷2-核心机制/14-线程与 Handler 消息机制/"),
                    ("15 内存", "02-卷2-核心机制/15-内存管理全链路/"),
                    ("16 IO", "02-卷2-核心机制/16-IO 与存储/"),
                ],
            ),
            (
                "栈与运行时",
                [
                    ("17 网络", "02-卷2-核心机制/17-网络与连接/"),
                    ("18 输入", "02-卷2-核心机制/18-输入系统/"),
                    ("19 显示", "02-卷2-核心机制/19-显示与渲染/"),
                    ("20 ART", "02-卷2-核心机制/20-ART 运行时/"),
                    ("21 电源", "02-卷2-核心机制/21-电源与续航/"),
                    ("22 四大组件", "02-卷2-核心机制/22-Android四大组件/"),
                    ("23 程序加载", "02-卷2-核心机制/23-程序加载与执行/"),
                ],
            ),
        ],
    ),
    (
        "03-卷3-调查工具",
        "3",
        "调查工具",
        "怎么抓现场",
        [
            (
                "采集",
                [
                    ("24 Perfetto", "03-卷3-调查工具/24-Perfetto 全栈使用/"),
                    ("25 ftrace", "03-卷3-调查工具/25-Systrace 与 ftrace/"),
                    ("26 Bugreport", "03-卷3-调查工具/26-Bugreport 与 DropBox/"),
                    ("27 Dumpsys", "03-卷3-调查工具/27-Dumpsys 全景与各视角速查/"),
                    ("28 am", "03-卷3-调查工具/28-am 命令与系统服务交互/"),
                    ("29 Hprof", "03-卷3-调查工具/29-Hprof 与内存分析/"),
                    ("30 Native调试", "03-卷3-调查工具/30-断点与 Native 调试/"),
                    ("31 Oncall", "03-卷3-调查工具/31-Oncall 与应急响应/"),
                ],
            ),
        ],
    ),
    (
        "04-卷4-稳定性症状",
        "4",
        "稳定性症状",
        "症状 → 根因",
        [
            (
                "主战场",
                [
                    ("30 方法论", "04-卷4-稳定性症状/30-稳定性调查方法论/"),
                    ("31 ANR", "04-卷4-稳定性症状/31-ANR 深度/"),
                    ("32 Java异常", "04-卷4-稳定性症状/32-Java 异常/"),
                    ("33 Native异常", "04-卷4-稳定性症状/33-Native 异常/"),
                    ("34 OOM", "04-卷4-稳定性症状/34-内存与 OOM/"),
                    ("35 Watchdog", "04-卷4-稳定性症状/35-系统无响应（SWT · Watchdog）/"),
                    ("36 HANG", "04-卷4-稳定性症状/36-HANG 与死锁/"),
                    ("37 Kernel", "04-卷4-稳定性症状/37-Kernel Exception/"),
                    ("38 REBOOT", "04-卷4-稳定性症状/38-REBOOT/"),
                ],
            ),
        ],
    ),
    (
        "05-卷5-性能工程与治理",
        "5",
        "性能治理",
        "性能专项 + 事前治理",
        [
            (
                "性能",
                [
                    ("39 基线", "05-卷5-性能工程与治理/39-性能基线与回归防劣化/"),
                    ("40 冷启动", "05-卷5-性能工程与治理/40-应用启动性能/"),
                    ("41 滑动", "05-卷5-性能工程与治理/41-滑动与渲染性能/"),
                    ("42 低配机", "05-卷5-性能工程与治理/42-低配机适配/"),
                    ("43 WebView", "05-卷5-性能工程与治理/43-WebView 与 Hybrid 性能/"),
                ],
            ),
            (
                "治理",
                [
                    ("44 SLI/SLO", "05-卷5-性能工程与治理/44-稳定性指标体系（SLI · SLO）/"),
                    ("45 APM", "05-卷5-性能工程与治理/45-APM 架构与自研实践/"),
                    ("46 告警", "05-卷5-性能工程与治理/46-告警体系与降噪/"),
                    ("47 灰度", "05-卷5-性能工程与治理/47-变更管理与灰度发布/"),
                    ("48 AI调试", "05-卷5-性能工程与治理/48-AI-Native 调试/"),
                ],
            ),
        ],
    ),
    (
        "06-卷6-案例实战",
        "6",
        "案例实战",
        "综合演练",
        [
            (
                "案例",
                [
                    ("49 启动", "06-卷6-案例实战/49-启动性能案例/"),
                    ("50 ANR", "06-卷6-案例实战/50-ANR 与系统无响应案例/"),
                    ("51 崩溃内存", "06-卷6-案例实战/51-崩溃与内存案例/"),
                    ("52 整机稳定性", "06-卷6-案例实战/52-性能与整机稳定性案例/"),
                ],
            ),
        ],
    ),
    (
        "07-卷7-架构师串讲（面试专项）",
        "7",
        "架构师串讲",
        "面试向 · 三维横切",
        [
            (
                "归因",
                [
                    ("冷启动慢", "07-卷7-架构师串讲（面试专项）/01-冷启动慢的全栈归因.md"),
                    ("Native泄漏", "07-卷7-架构师串讲（面试专项）/02-Native内存泄漏的跨维度排查.md"),
                    ("后台IO", "07-卷7-架构师串讲（面试专项）/03-后台IO卡顿-cgroup-io-weight调度真相.md"),
                ],
            ),
            (
                "全景+优化",
                [
                    ("应用冷启动全景", "07-卷7-架构师串讲（面试专项）/04-应用冷启动全景：从按键到首帧的架构地图.md"),
                    ("系统冷开机全景", "07-卷7-架构师串讲（面试专项）/05-系统冷开机全景：从电源键到桌面的可观测性地图.md"),
                    ("应用冷启动优化", "07-卷7-架构师串讲（面试专项）/06-应用冷启动优化：4阶段闭环+8手段+5业内实践.md"),
                    ("系统冷开机优化", "07-卷7-架构师串讲（面试专项）/07-系统冷开机优化：5段诊断+10手段+5业内实践.md"),
                ],
            ),
            (
                "架构图",
                [
                    ("Binder图", "07-卷7-架构师串讲（面试专项）/08-Binder分层架构图.md"),
                    ("cgroup图", "07-卷7-架构师串讲（面试专项）/09-cgroup-oomadj-CPU-IO调度组串联图.md"),
                    ("IO图", "07-卷7-架构师串讲（面试专项）/10-IO分层架构图.md"),
                    ("内存图", "07-卷7-架构师串讲（面试专项）/11-内存分层架构图.md"),
                    ("AMS图", "07-卷7-架构师串讲（面试专项）/12-AMS四大组件架构图.md"),
                    ("能力地图", "07-卷7-架构师串讲（面试专项）/13-Activity能力地图.md"),
                ],
            ),
        ],
    ),
]

_SKIP_DIR_NAMES = frozenset(
    {
        "bridge",
        "appendix",
        "appendices",
        "assets",
        "images",
        "img",
        "scripts",
        "_archive",
        "_studio",
        "_drafts",
        "old",
    }
)


def render_book_panorama() -> str:
    """首页分层全景：7 卷 × 章/篇芯片，一屏扫完全书结构。"""
    rows: list[str] = []
    for module, vol_no, short, role, bands in BOOK_PANORAMA:
        slug = module_media_slug(module)
        vol_href = attr_href(to_site_href(f"{module}/"))
        band_parts: list[str] = []
        for band_name, chips in bands:
            chip_html = "".join(
                f'<a class="jk-panorama__chip" href="{attr_href(to_site_href(path))}">{html.escape(label)}</a>'
                for label, path in chips
            )
            band_parts.append(
                f'<div class="jk-panorama__band">'
                f'<span class="jk-panorama__band-label">{html.escape(band_name)}</span>'
                f'<div class="jk-panorama__chips">{chip_html}</div>'
                f"</div>"
            )
        rows.append(
            f'  <div class="jk-panorama__row jk-panorama__row--{html.escape(slug)}">\n'
            f'    <a class="jk-panorama__rail" href="{vol_href}">'
            f'<span class="jk-panorama__vol">卷 {html.escape(vol_no)}</span>'
            f'<span class="jk-panorama__name">{html.escape(short)}</span>'
            f'<span class="jk-panorama__role">{html.escape(role)}</span>'
            f"</a>\n"
            f'    <div class="jk-panorama__body">\n'
            f'      {"".join(band_parts)}\n'
            f"    </div>\n"
            f"  </div>"
        )

    flow = (
        '<div class="jk-panorama__flow" aria-hidden="true">'
        '<span>学机制</span><span class="jk-panorama__arrow">→</span>'
        "<span>查问题</span>"
        '<span class="jk-panorama__arrow">→</span>'
        "<span>性能治理</span>"
        '<span class="jk-panorama__arrow">→</span>'
        "<span>案例 / 串讲</span>"
        "</div>"
    )

    return (
        '<section class="jk-panorama" markdown="0" aria-label="全书分层全景">\n'
        '  <div class="jk-panorama__head">\n'
        '    <p class="jk-panorama__title"><strong>全书分层全景</strong></p>\n'
        '    <p class="jk-panorama__lead">'
        "7 卷 · 56 章级主题 — 从上电到治理，按层点进对应章</p>\n"
        f"    {flow}\n"
        "  </div>\n"
        '  <div class="jk-panorama__stack">\n'
        + "\n".join(rows)
        + "\n  </div>\n"
        '  <p class="jk-panorama__scroll" aria-hidden="true">下滑查看站点导览</p>\n'
        "</section>\n\n"
    )


def _count_public_articles(content_root) -> int:
    """与 generate_article_catalog 一致的正文计数。"""
    total = 0
    for mod in PUBLIC_MODULES:
        mod_dir = content_root / mod
        if not mod_dir.is_dir():
            continue
        for path in mod_dir.rglob("*.md"):
            if not path.is_file():
                continue
            name = path.name.lower()
            if name == "index.md" or name.startswith("readme"):
                continue
            if is_meta_file(path.name):
                continue
            try:
                rel = path.relative_to(content_root)
            except ValueError:
                continue
            if any(part.lower() in _SKIP_DIR_NAMES for part in rel.parts):
                continue
            if is_excluded_path(rel):
                continue
            total += 1
    return total


def _render_problem_index_row(problem: str, links: list[tuple[str, str]]) -> str:
    link_html = "".join(
        f'        <a class="jk-problem-index__link" href="{attr_href(to_site_href(path))}">'
        f"{html.escape(label)}</a>\n"
        for label, path in links
    )
    return (
        f'    <li class="jk-problem-index__item">\n'
        f'      <span class="jk-problem-index__label">{html.escape(problem)}</span>\n'
        f'      <span class="jk-problem-index__links">\n'
        f"{link_html}"
        f"      </span>\n"
        f"    </li>"
    )


def render_problem_index() -> str:
    rows = "\n".join(_render_problem_index_row(problem, links) for problem, links in PROBLEM_INDEX)
    return (
        f'<details class="jk-collapsible" open markdown="0">\n'
        f'  <summary>按问题进入</summary>\n'
        f'  <div class="jk-collapsible__body">\n'
        f'    <nav class="jk-problem-index" aria-label="按问题进入">\n'
        f'      <ul class="jk-problem-index__items">\n'
        f"{rows}\n"
        f"      </ul>\n"
        f"    </nav>\n"
        f"  </div>\n"
        f"</details>\n\n"
    )


def build_reader_homepage(repo_root: Path | None = None, docs_dir: Path | None = None) -> str:
    root = docs_dir or repo_root or Path(__file__).resolve().parent.parent.parent
    # 优先按仓库源统计（与文章总目录一致）；docs 仅作回退
    count_root = repo_root or root
    article_count = _count_public_articles(count_root)
    if article_count == 0 and root != count_root:
        article_count = _count_public_articles(root)

    hero = render_page_hero(
        "稳知库 · Android 稳定性架构师系列",
        "从启动到性能 — 以稳定性问题为中心、横跨 Kernel / Native / Framework 的体系化参考。"
        "按 7 卷组织：平台启动、机制、工具、症状、性能治理、案例，外加架构师面试串讲。",
        chips=[
            "AOSP 17 + android17-6.18",
            f"{article_count} 篇文章",
            "7 卷 · 书章 + 串讲",
        ],
    )

    latest = render_section_title("最新更新") + render_article_list(
        collect_latest_article_items(root, limit=12),
        aria_label="最新更新",
        list_class="jk-article-list--latest",
    )
    modules = render_section_title("模块导览") + render_feed_grid(
        build_module_feed_cards(),
        grid_class="jk-feed-grid--modules",
    )

    catalog = (
        render_section_title("全站文章目录")
        + '<p class="jk-catalog-cta" markdown="0">'
        + f'共 <strong>{article_count}</strong> 篇文章。'
        + '按 <strong>卷 → 章 → 篇</strong> 浏览，表格支持跳转：'
        + f' <a href="{attr_href(to_site_href("文章总目录.md"))}">打开文章总目录</a>。'
        + "</p>\n\n"
    )

    problem_index = render_problem_index()

    promo = render_promo()
    foot = '<p class="jk-foot">© JacobKing · Stability Matrix Course</p>\n'

    # 全景置顶；其后保持原有 Hero / 模块 / 目录 / 问题索引 / 最新更新
    panorama = render_book_panorama()
    body = panorama + hero + modules + catalog + problem_index + latest + promo + foot
    return landing_frontmatter("Home") + body


def build_public_readme(repo_root: Path | None = None, docs_dir: Path | None = None) -> str:
    return build_reader_homepage(repo_root, docs_dir=docs_dir)


def sanitize_readme(src: str) -> str:
    _ = src
    return build_reader_homepage()
