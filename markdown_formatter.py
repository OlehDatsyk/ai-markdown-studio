"""
markdown_formatter.py
---------------------------------
Deterministic (non-AI) Markdown tooling: table of contents generation,
table generation, checklists, code block wrapping, anchor-link slugs,
emoji lookup, and link validation. These utilities power the
"Markdown Tools" panel and never require an AI API key.
"""

import re
from typing import List, Optional
from urllib.parse import urlparse

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")

# A small, curated emoji shortcode table for READMEs / changelogs.
EMOJI_MAP = {
    "rocket": "🚀", "sparkles": "✨", "bug": "🐛", "fire": "🔥",
    "warning": "⚠️", "check": "✅", "cross": "❌", "book": "📖",
    "wrench": "🔧", "gear": "⚙️", "lock": "🔒", "unlock": "🔓",
    "star": "⭐", "tada": "🎉", "memo": "📝", "package": "📦",
    "bulb": "💡", "art": "🎨", "zap": "⚡", "shield": "🛡️",
    "chart": "📊", "computer": "💻", "globe": "🌐", "clock": "⏱️",
    "recycle": "♻️", "construction": "🚧", "test_tube": "🧪",
}


def slugify(text: str) -> str:
    """Convert a heading into a GitHub-compatible anchor slug."""
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    slug = re.sub(r"-{2,}", "-", slug)
    return slug.strip("-")


def generate_toc(content: str, max_depth: int = 3, title: str = "Table of Contents") -> str:
    """Build a nested Markdown table of contents from the headings in `content`."""
    lines = []
    seen_slugs = {}
    for match in _HEADING_RE.finditer(content):
        level = len(match.group(1))
        if level > max_depth:
            continue
        text = match.group(2).strip()
        base_slug = slugify(text)
        count = seen_slugs.get(base_slug, 0)
        slug = base_slug if count == 0 else f"{base_slug}-{count}"
        seen_slugs[base_slug] = count + 1

        indent = "  " * (level - 1)
        lines.append(f"{indent}- [{text}](#{slug})")

    if not lines:
        return f"## {title}\n\n_No headings found in this document yet._\n"

    return f"## {title}\n\n" + "\n".join(lines) + "\n"


def generate_table(headers: List[str], rows: List[List[str]], alignment: str = "left") -> str:
    """Build a GitHub-flavored Markdown table."""
    align_map = {
        "left": ":---",
        "center": ":---:",
        "right": "---:",
    }
    sep = align_map.get(alignment, ":---")

    header_row = "| " + " | ".join(h.strip() for h in headers) + " |"
    sep_row = "| " + " | ".join(sep for _ in headers) + " |"
    body_rows = []
    for row in rows:
        cells = list(row) + [""] * (len(headers) - len(row))
        body_rows.append("| " + " | ".join(str(c) for c in cells[: len(headers)]) + " |")

    return "\n".join([header_row, sep_row, *body_rows]) + "\n"


def generate_checklist(items: List[str], checked: Optional[List[bool]] = None) -> str:
    """Build a Markdown task list (GitHub checkbox syntax)."""
    checked = checked or [False] * len(items)
    checked = checked + [False] * (len(items) - len(checked))
    lines = []
    for item, is_checked in zip(items, checked):
        box = "x" if is_checked else " "
        lines.append(f"- [{box}] {item}")
    return "\n".join(lines) + "\n"


def generate_code_block(language: str, code: str) -> str:
    """Wrap code in a fenced Markdown code block."""
    lang = (language or "").strip()
    fenced = code if not code.endswith("\n") else code[:-1]
    return f"```{lang}\n{fenced}\n```\n"


def generate_badges(project_name: str, license_name: str = "MIT", extra: Optional[List[str]] = None) -> str:
    """Generate a row of common shields.io GitHub badges."""
    slug = project_name.strip().replace(" ", "%20") or "project"
    badges = [
        f"![{project_name or 'Project'}](https://img.shields.io/badge/project-{slug}-informational.svg)",
        f"![License](https://img.shields.io/badge/license-{license_name}-blue.svg)",
        "![Build](https://img.shields.io/badge/build-passing-brightgreen.svg)",
        "![Version](https://img.shields.io/badge/version-1.0.0-informational.svg)",
        "![Python](https://img.shields.io/badge/python-3.13-blue.svg)",
    ]
    if extra:
        badges.extend(extra)
    return " ".join(badges) + "\n"


def insert_emoji(text: str) -> str:
    """Replace :shortcode: patterns with their emoji equivalent."""
    def _replace(m):
        code = m.group(1)
        return EMOJI_MAP.get(code, m.group(0))

    return re.sub(r":([a-zA-Z0-9_]+):", _replace, text)


def validate_links(content: str) -> dict:
    """
    Validate Markdown links in `content` without making network calls.
    Flags empty URLs, malformed URLs, and bare/unescaped links.
    Returns a summary dict with per-link results.
    """
    results = []
    for match in _LINK_RE.finditer(content):
        label, url = match.group(1), match.group(2).strip()
        issues = []

        if not url:
            issues.append("Empty URL")
        else:
            parsed = urlparse(url)
            is_anchor = url.startswith("#")
            is_relative = not parsed.scheme and not is_anchor
            if parsed.scheme and parsed.scheme not in ("http", "https", "mailto"):
                issues.append(f"Unusual scheme '{parsed.scheme}'")
            if parsed.scheme in ("http", "https") and not parsed.netloc:
                issues.append("Missing domain")
            if " " in url:
                issues.append("URL contains unencoded spaces")
            if is_relative:
                issues.append("Relative link (not verifiable offline)")

        if not label.strip():
            issues.append("Empty link text (bad for accessibility)")

        results.append({
            "text": label,
            "url": url,
            "valid": len([i for i in issues if "Relative" not in i]) == 0,
            "issues": issues,
        })

    valid_count = sum(1 for r in results if r["valid"])
    return {
        "total_links": len(results),
        "valid_links": valid_count,
        "flagged_links": len(results) - valid_count,
        "links": results,
    }


def word_count(text: str) -> int:
    return len((text or "").split())


def char_count(text: str) -> int:
    return len(text or "")
