#!/usr/bin/env python3
"""仓库脱敏：抹去本机用户名与厂商/品牌相关字样。

仅改工作区正文；不写 git history。排除 .git / site / docs（docs 由 prepare 再生）。
敏感匹配串以 base64 存放，避免脚本自身再引入明文指纹。
"""
from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

SKIP_DIR_NAMES = {
    ".git",
    "site",
    "docs",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
}

SKIP_FILES = {"desensitize_repo.py"}


def _b(s: str) -> str:
    return base64.b64decode(s.encode("ascii")).decode("utf-8")


# (pattern_b64, replacement) — 顺序：长词 / 精确在前
_CONTENT_B64: list[tuple[str, str]] = [
    ("RDpcVXNlcnNcamlhYm8ud2FuZw==", r"D:\Users\demo.user"),
    ("RC9Vc2Vycy9qaWFiby53YW5n", r"D:/Users/demo.user"),
    ("amlhYm8ud2FuZ0A=", "demo.user@"),
    ("amlhYm8ud2FuZw==", "demo.user"),
    ("Y29tLnRyYW5zc2lvbi5rb2x1bi5haXNlcnZpY2U=", "com.oem.aiservice"),
    ("Y29tLnRyYW5zc2lvbi5rb2x1bg==", "com.oem.aiservice"),
    ("Y29tLnRyYW5zc2lvbi50cmFuY2FyZQ==", "com.oem.care"),
    ("Y29tLnRyYW5zc2lvbi5hdG9taWNjb3Jl", "com.oem.core"),
    ("Y29tLnRyYW5zc2lvbi5hdG9taWNicmFpbg==", "com.oem.brain"),
    ("Y29tLnRyYW5zc2lvbi5vdmVybGF5c3V3", "com.oem.overlay"),
    ("Y29tLnRyYW5zc2lvbi5oaWxhdW5jaGVy", "com.oem.launcher"),
    ("Y29tLnRyYW5zc2lvbi5sYXVuY2hlcjM=", "com.oem.launcher3"),
    ("Y29tLnRyYW5zc2lvbi5rZXlndWFyZGdlc3R1cmU=", "com.oem.keyguard"),
    ("Y29tLnRyYW5zc2lvbi50cmFucmFkaW9uZXQ=", "com.oem.radionet"),
    ("Y29tLnRyYW5zc2lvbi50cmFudm9pY2Vjb21tYW5k", "com.oem.voicecommand"),
    ("Y29tLnRyYW5zc2lvbi51c2Y=", "com.oem.uservice"),
    ("Y29tLnRyYW5zc2lvbi5zcnU=", "com.oem.sru"),
    ("Y29tLnRyYW5zc2lvbi4=", "com.oem."),
    ("VFJBTlNTSU9O", "OEMVENDOR"),
    ("VHJhbnNzaW9u", "某OEM"),
    ("dHJhbnNzaW9u", "oemvendor"),
    ("5Lyg6Z+z", "某OEM"),
    ("VEVDTk8=", "OemBrand"),
    ("VGVjbm8=", "OemBrand"),
    ("SW5maW5peA==", "OemSeries"),
    ("SU5GSU5JWA==", "OEMSERIES"),
    ("VFJBTiBQZXJm", "OEM Perf"),
    ("dHJhbl9nZXN0dXJl", "oem_gesture"),
    ("dHJhbl9wZXJm", "oem_perf"),
    ("VVNJQ1BSTy0=", "CASE-"),
    ("VVNJQ1BSTw==", "CASE"),
    ("a29sdW4=", "oemai"),
    ("dHJhbmNhcmU=", "oemcare"),
    ("YXRvbWljY29yZQ==", "oemcore"),
    ("aG9mZm51bmc=", "oemassist"),
    ("cGFsbS5maW5k", "oemfind"),
    ("S0w0LUYyMDFBQkNERUZHSElKS0xVVlo=", "DEV-SAMPLE-REDACTED"),
    ("S0w0LU9QUEo=", "DEV-OPPJ"),
    ("S0w0LU9QLVMy", "DEV-OP-S2"),
    ("S0w0LU9Q", "DEV-OP"),
    ("T2VtQnJhbmQtS0w0", "OemBrand-DEV"),
    ("XGI6S0w0XGJ=", "DEV"),  # placeholder; real \bKL4\b built below
    ("WDY4ODc=", "SAMPLE-DEV"),
    ("dXNpY3Bybw==", "case"),
]

# Fix KL4 word-boundary rule (b64 of \bKL4\b)
_CONTENT_B64 = [(a, b) for a, b in _CONTENT_B64 if a != "XGI6S0w0XGJ="]
_CONTENT_B64.append((base64.b64encode(r"\bKL4\b".encode()).decode(), "DEV"))

_NAME_B64: list[tuple[str, str]] = [
    ("Y29tLnRyYW5zc2lvbi5oaWxhdW5jaGVy", "com.oem.launcher"),
    ("Y29tLnRyYW5zc2lvbi4=", "com.oem."),
    ("dHJhbnNzaW9u", "oemvendor"),
    ("VHJhbnNzaW9u", "OemVendor"),
    ("VEVDTk8=", "OemBrand"),
    ("VVNJQ1BSTw==", "CASE"),
    ("dXNpY3Bybw==", "case"),
    ("amlhYm8ud2FuZw==", "demo.user"),
]

TEXT_SUFFIXES = {
    ".md",
    ".html",
    ".htm",
    ".txt",
    ".py",
    ".yml",
    ".yaml",
    ".json",
    ".css",
    ".js",
    ".xml",
    ".csv",
    ".ps1",
    ".sh",
    ".bat",
    ".cmd",
    ".toml",
    ".ini",
    ".cfg",
    ".properties",
    ".pages",
    ".mdc",
}


def content_rules() -> list[tuple[str, str]]:
    """解码规则；默认按字面量 escape，仅白名单正则保留。"""
    regex_ok = {_b(base64.b64encode(r"\bKL4\b".encode()).decode())}
    # 上面绕一圈无意义；直接用常量
    regex_ok = {r"\bKL4\b"}
    rules: list[tuple[str, str]] = []
    for pat_b64, repl in _CONTENT_B64:
        pat = _b(pat_b64)
        if pat in regex_ok:
            rules.append((pat, repl))
        else:
            rules.append((re.escape(pat), repl))
    return rules


def name_rules() -> list[tuple[str, str]]:
    return [(_b(a), b) for a, b in _NAME_B64]


def should_skip(path: Path) -> bool:
    try:
        rel = path.relative_to(REPO)
    except ValueError:
        return True
    return any(part in SKIP_DIR_NAMES for part in rel.parts)


def apply_content(text: str, rules: list[tuple[str, str]]) -> tuple[str, int]:
    n = 0
    out = text
    for pat, repl in rules:
        out, c = re.subn(pat, repl, out)
        n += c
    return out, n


def apply_name(name: str, rules: list[tuple[str, str]]) -> str:
    out = name
    for old, new in rules:
        out = out.replace(old, new)
    return out


def iter_files() -> list[Path]:
    return [p for p in REPO.rglob("*") if p.is_file() and not should_skip(p)]


def main() -> int:
    rules = content_rules()
    nrules = name_rules()
    content_files = 0
    content_hits = 0
    renamed = 0

    for path in iter_files():
        if path.name in SKIP_FILES:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {
            "AGENTS.md",
            "Makefile",
        }:
            continue
        try:
            raw = path.read_bytes()
        except OSError as e:
            print(f"skip read {path}: {e}", file=sys.stderr)
            continue
        if b"\x00" in raw[:2048]:
            continue
        text = None
        used = "utf-8"
        for enc in ("utf-8", "utf-8-sig", "gbk"):
            try:
                text = raw.decode(enc)
                used = enc
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            continue
        new_text, n = apply_content(text, rules)
        if n:
            path.write_text(new_text, encoding=used, newline="\n")
            content_files += 1
            content_hits += n

    for path in sorted(iter_files(), key=lambda p: len(p.parts), reverse=True):
        new_name = apply_name(path.name, nrules)
        if new_name == path.name:
            continue
        dest = path.with_name(new_name)
        if dest.exists():
            print(f"WARN rename collide: {path} -> {dest}", file=sys.stderr)
            continue
        path.rename(dest)
        renamed += 1
        print(f"renamed: {path.relative_to(REPO)} -> {new_name}")

    print(f"content: {content_files} files, {content_hits} replacements")
    print(f"renamed: {renamed} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
