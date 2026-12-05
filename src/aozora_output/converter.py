"""Core HTML/XHTML to Aozora Bunko format text converter."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Iterable, Optional
from xml.etree import ElementTree as ET


# Kanji / CJK Ideograph detection for smart ruby bar (｜) insertion
_KANJI_RE = re.compile(
    r"^[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff々〆〇ヶ]+$"
)
_SINGLE_KANJI_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff々〆〇ヶ]"
)

_BLOCK_TAGS = {
    "address",
    "article",
    "aside",
    "blockquote",
    "dd",
    "div",
    "dl",
    "dt",
    "figcaption",
    "figure",
    "footer",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "header",
    "hr",
    "li",
    "main",
    "nav",
    "ol",
    "p",
    "pre",
    "section",
    "table",
    "tr",
    "ul",
}

_SKIP_TAGS = {"script", "style", "head", "title", "meta", "link", "noscript"}


@dataclass
class AozoraOptions:
    """Configuration options for Aozora Bunko text conversion."""

    encoding: str = "utf-8"
    newline: str = "system"
    include_header: bool = True
    heading_notes: bool = True
    page_break: bool = True
    include_images: bool = True
    always_ruby_bar: bool = False
    bold_notes: bool = False
    bouten_notes: bool = True


def _local_name(tag: object) -> str:
    """Return lowercase local XML/HTML tag name, stripping any namespace."""
    if not isinstance(tag, str):
        return ""
    if "}" in tag:
        return tag.rsplit("}", 1)[1].lower()
    return tag.lower()


def _is_kanji_only(text: str) -> bool:
    return bool(text) and bool(_KANJI_RE.match(text))


def _ends_with_kanji(text: str) -> bool:
    if not text:
        return False
    return bool(_SINGLE_KANJI_RE.match(text[-1]))


def _normalize_inline_ws(text: str) -> str:
    """Collapse ASCII whitespace runs (newlines/tabs/spaces) to a single space,
    while preserving full-width Japanese spaces (U+3000)."""
    return re.sub(r"[ \t\r\n\f\v]+", " ", text)


def _format_ruby(base: str, rt: str, prev_text: str, always_bar: bool) -> str:
    """Format a single ruby pair in Aozora Bunko notation."""
    base = base.strip()
    rt = rt.strip()
    if not base:
        return ""
    if not rt:
        return base

    needs_bar = always_bar or (not _is_kanji_only(base)) or _ends_with_kanji(prev_text)
    if needs_bar:
        return f"｜{base}《{rt}》"
    return f"{base}《{rt}》"


def _has_bouten_class(elem: object) -> bool:
    """Check if an element has a class or style indicating Japanese bouten (傍点)."""
    cls = (elem.get("class") or "").lower()
    style = (elem.get("style") or "").lower()
    if any(k in cls for k in ("bouten", "sesame", "em-dot", "em-sesame", "kenten")):
        return True
    if "text-emphasis" in style:
        return True
    return False


class AozoraConverter:
    """Converts XHTML/HTML element trees (such as Calibre OEB spine items) to Aozora Bunko text."""

    def __init__(self, options: Optional[AozoraOptions] = None) -> None:
        self.options = options or AozoraOptions()

    def convert_oeb(self, oeb_book: object) -> str:
        """Convert a Calibre OEBBook instance to an Aozora Bunko formatted string."""
        parts: list[str] = []

        if self.options.include_header:
            header = self._build_header(oeb_book)
            if header:
                parts.append(header)

        chapter_texts: list[str] = []
        for item in oeb_book.spine:
            data = item.data
            if data is None:
                continue
            text = self.convert_element(data)
            if text.strip():
                chapter_texts.append(text.strip())

        if chapter_texts:
            separator = "\n\n［＃改ページ］\n\n" if self.options.page_break else "\n\n"
            parts.append(separator.join(chapter_texts))

        result = "\n\n".join(parts).strip() + "\n"
        return self._apply_newlines(result)

    def convert_html_string(self, html_str: str) -> str:
        """Convert a raw XHTML/HTML string to Aozora Bunko text (useful for testing)."""
        try:
            root = ET.fromstring(html_str)
        except ET.ParseError:
            # Wrap fragment if needed
            root = ET.fromstring(f"<div>{html_str}</div>")
        text = self.convert_element(root).strip()
        if text:
            text += "\n"
        return self._apply_newlines(text)

    def convert_element(self, root: object) -> str:
        """Convert an ElementTree / lxml element (e.g. <html> or <body>) to Aozora text."""
        body = self._find_body(root)
        target = body if body is not None else root
        buf: list[str] = []
        self._walk(target, buf)
        raw = "".join(buf)
        return self._cleanup_text(raw)

    def _build_header(self, oeb_book: object) -> str:
        lines: list[str] = []
        metadata = getattr(oeb_book, "metadata", None)
        if metadata is not None:
            titles = getattr(metadata, "title", None)
            if titles:
                title_str = str(titles[0]).strip()
                if title_str:
                    lines.append(title_str)

            creators = getattr(metadata, "creator", None)
            if creators:
                author_names = [str(c).strip() for c in creators if str(c).strip()]
                if author_names:
                    lines.append("・".join(author_names))

        if not lines:
            return ""
        lines.append("")
        lines.append("-------------------------------------------------------")
        return "\n".join(lines)

    def _find_body(self, root: object) -> Optional[object]:
        if _local_name(getattr(root, "tag", "")) == "body":
            return root
        for child in root:
            if _local_name(getattr(child, "tag", "")) == "body":
                return child
        return None

    def _last_char_context(self, buf: list[str]) -> str:
        for chunk in reversed(buf):
            if chunk:
                return chunk
        return ""

    def _walk(self, elem: object, buf: list[str]) -> None:
        tag = _local_name(getattr(elem, "tag", ""))
        if not tag or tag in _SKIP_TAGS:
            return

        if tag == "br":
            buf.append("\n")
            return

        if tag == "hr":
            buf.append("\n［＃区切り線］\n")
            return

        if tag == "ruby":
            self._handle_ruby(elem, buf)
            return

        if tag == "img":
            self._handle_image(elem, buf)
            return

        if tag == "svg":
            self._handle_svg(elem, buf)
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._handle_heading(tag, elem, buf)
            return

        if tag == "blockquote":
            self._handle_blockquote(elem, buf)
            return

        if tag == "li":
            buf.append("\n・")
            self._walk_children(elem, buf)
            buf.append("\n")
            return

        # Inline emphasis / bouten / bold
        if self.options.bouten_notes and _has_bouten_class(elem):
            inner = self._render_children(elem).strip()
            if inner:
                buf.append(f"［＃傍点］{inner}［＃傍点終わり］")
            return

        if self.options.bold_notes and tag in ("strong", "b"):
            inner = self._render_children(elem).strip()
            if inner:
                buf.append(f"［＃太字］{inner}［＃太字終わり］")
            return

        is_block = tag in _BLOCK_TAGS
        if is_block:
            buf.append("\n")

        self._walk_children(elem, buf)

        if is_block:
            buf.append("\n")

    def _walk_children(self, elem: object, buf: list[str]) -> None:
        if getattr(elem, "text", None):
            buf.append(_normalize_inline_ws(elem.text))
        for child in elem:
            self._walk(child, buf)
            if getattr(child, "tail", None):
                buf.append(_normalize_inline_ws(child.tail))

    def _render_children(self, elem: object) -> str:
        sub: list[str] = []
        self._walk_children(elem, sub)
        return "".join(sub)

    def _handle_ruby(self, elem: object, buf: list[str]) -> None:
        """Handle <ruby> with either <rb>/<rt> pairs or direct text + <rt>."""
        pairs: list[tuple[str, str]] = []
        current_base: list[str] = []

        if getattr(elem, "text", None):
            current_base.append(_normalize_inline_ws(elem.text))

        for child in elem:
            ctag = _local_name(getattr(child, "tag", ""))
            if ctag == "rp":
                # Skip fallback parentheses
                pass
            elif ctag == "rb":
                current_base.append(self._render_children(child))
            elif ctag == "rt":
                rt_text = self._render_children(child)
                base_text = "".join(current_base)
                pairs.append((base_text, rt_text))
                current_base = []
            else:
                current_base.append(self._render_children(child))

            if getattr(child, "tail", None):
                current_base.append(_normalize_inline_ws(child.tail))

        if current_base:
            leftover = "".join(current_base).strip()
            if leftover:
                pairs.append((leftover, ""))

        for base_text, rt_text in pairs:
            prev = self._last_char_context(buf)
            formatted = _format_ruby(
                base_text, rt_text, prev, self.options.always_ruby_bar
            )
            if formatted:
                buf.append(formatted)

    def _handle_heading(self, tag: str, elem: object, buf: list[str]) -> None:
        text = self._render_children(elem).strip()
        if not text:
            return
        if self.options.heading_notes:
            if tag == "h1":
                label = "大見出し"
            elif tag == "h2":
                label = "中見出し"
            else:
                label = "小見出し"
            buf.append(f"\n\n［＃{label}］{text}［＃{label}終わり］\n\n")
        else:
            buf.append(f"\n\n{text}\n\n")

    def _handle_blockquote(self, elem: object, buf: list[str]) -> None:
        inner = self._cleanup_text(self._render_children(elem))
        if not inner:
            return
        buf.append(f"\n\n［＃ここから２字下げ］\n{inner}\n［＃ここで字下げ終わり］\n\n")

    def _handle_image(self, elem: object, buf: list[str]) -> None:
        if not self.options.include_images:
            return
        src = elem.get("src") or ""
        alt = (elem.get("alt") or "").strip()
        filename = os.path.basename(src) if src else ""
        if alt and filename:
            buf.append(f"\n［＃{alt}（{filename}）入る］\n")
        elif filename:
            buf.append(f"\n［＃挿絵（{filename}）入る］\n")
        elif alt:
            buf.append(f"\n［＃{alt}］\n")

    def _handle_svg(self, elem: object, buf: list[str]) -> None:
        if not self.options.include_images:
            return
        for child in elem.iter():
            if _local_name(getattr(child, "tag", "")) == "image":
                href = (
                    child.get("{http://www.w3.org/1999/xlink}href")
                    or child.get("href")
                    or ""
                )
                filename = os.path.basename(href) if href else ""
                if filename:
                    buf.append(f"\n［＃挿絵（{filename}）入る］\n")

    def _cleanup_text(self, text: str) -> str:
        """Normalize line endings and strip redundant spaces around newlines."""
        lines = text.split("\n")
        cleaned: list[str] = []
        for line in lines:
            # Strip trailing ASCII whitespace, preserve leading full-width space (　)
            line = re.sub(r"[ \t]+$", "", line)
            line = re.sub(r"^[ \t]+", "", line)
            cleaned.append(line)

        joined = "\n".join(cleaned)
        # Collapse 3+ consecutive newlines to 2
        joined = re.sub(r"\n{3,}", "\n\n", joined)
        return joined.strip()

    def _apply_newlines(self, text: str) -> str:
        nl = self.options.newline.lower()
        if nl == "crlf" or (nl == "system" and os.linesep == "\r\n"):
            return text.replace("\n", "\r\n")
        if nl == "cr":
            return text.replace("\n", "\r")
        return text

    def encode_text(self, text: str) -> bytes:
        """Encode converted text using the configured encoding."""
        enc = self.options.encoding.lower()
        if enc in ("shift_jis", "sjis", "cp932"):
            # cp932 is Windows Shift_JIS superset, standard for Japanese Aozora tools
            target_enc = "cp932" if enc in ("shift_jis", "sjis", "cp932") else enc
            return text.encode(target_enc, errors="replace")
        return text.encode(enc, errors="replace")
