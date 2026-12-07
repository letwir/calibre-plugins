"""Core HTML/XHTML to Aozora Bunko format text converter and .aozora archive packager."""

from __future__ import annotations

import io
import os
import posixpath
import re
import zipfile
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from urllib.parse import unquote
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


@dataclass
class AozoraPackage:
    """Converted Aozora text and its accompanying image/*.jpeg assets."""

    text: str
    images: Dict[str, bytes] = field(default_factory=dict)  # "image/<name>.jpeg" -> jpeg bytes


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


def _sanitize_filename_part(text: str) -> str:
    """Sanitize a metadata string for safe use in Windows/ZIP filenames while keeping Japanese."""
    cleaned = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", text.strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return cleaned


def _format_series_index(val: object) -> str:
    """Format Calibre series_index (e.g. 1.0 -> '1', 1.5 -> '1.5')."""
    if val is None:
        return ""
    s = str(val).strip()
    if not s:
        return ""
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
        return f"{f:g}"
    except ValueError:
        return _sanitize_filename_part(s)


def extract_book_meta(oeb_book: Optional[object]) -> Tuple[str, str, str]:
    """Extract sanitized (title, volume, author) from an OEBBook's metadata."""
    if oeb_book is None:
        return ("", "", "")
    metadata = getattr(oeb_book, "metadata", None)
    if metadata is None:
        return ("", "", "")

    title = ""
    titles = getattr(metadata, "title", None)
    if titles:
        title = _sanitize_filename_part(str(titles[0]))

    author = ""
    creators = getattr(metadata, "creator", None)
    if creators:
        names = [_sanitize_filename_part(str(c)) for c in creators if str(c).strip()]
        names = [n for n in names if n]
        if names:
            author = "・".join(names)

    volume = ""
    series_indices = getattr(metadata, "series_index", None)
    if series_indices:
        first = series_indices[0] if isinstance(series_indices, (list, tuple)) else series_indices
        volume = _format_series_index(first)
    if not volume:
        metas = getattr(metadata, "meta", None) or []
        for m in metas:
            m_name = getattr(m, "name", None) or (m.get("name") if hasattr(m, "get") else None)
            if m_name == "calibre:series_index":
                m_val = getattr(m, "value", None) or (m.get("content") if hasattr(m, "get") else None) or str(m)
                volume = _format_series_index(m_val)
                if volume:
                    break

    return (title, volume, author)


def build_txt_filename(oeb_book: Optional[object], fallback_stem: str = "book") -> str:
    """Build `<title>_<volume>_<author>.txt` omitting empty parts."""
    title, volume, author = extract_book_meta(oeb_book)
    parts = [p for p in (title, volume, author) if p]
    if parts:
        return "_".join(parts) + ".txt"
    safe_fallback = _sanitize_filename_part(fallback_stem) or "book"
    return f"{safe_fallback}.txt"


def build_image_prefix(oeb_book: Optional[object]) -> str:
    """Build `<title>_<volume>` prefix for image filenames, omitting empty parts."""
    title, volume, _ = extract_book_meta(oeb_book)
    parts = [p for p in (title, volume) if p]
    return "_".join(parts) if parts else "image"


def _to_jpeg_bytes(data: bytes, media_type: str = "") -> bytes:
    """Ensure image bytes are JPEG. Passes through existing JPEGs without re-encoding."""
    mt = (media_type or "").lower()
    if mt in ("image/jpeg", "image/jpg") or data.startswith(b"\xff\xd8\xff"):
        return data
    try:
        from PIL import Image

        with Image.open(io.BytesIO(data)) as img:
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                alpha_img = img.convert("RGBA")
                bg.paste(alpha_img, mask=alpha_img.split()[-1])
                rgb = bg
            else:
                rgb = img.convert("RGB")
            out = io.BytesIO()
            rgb.save(out, format="JPEG", quality=90)
            return out.getvalue()
    except Exception:
        # Fallback: return original bytes if Pillow is unavailable or image cannot be decoded
        return data


class _ImageRegistry:
    """Maps OEB image hrefs to sequential image/<title>_<volume>_<zero-filled>.jpeg paths."""

    def __init__(self, oeb_book: Optional[object] = None) -> None:
        self._prefix = build_image_prefix(oeb_book)
        self._href_to_item: Dict[str, object] = {}
        self._basename_to_item: Dict[str, object] = {}
        self._resolved_to_token: Dict[str, str] = {}
        self._ordered_entries: List[Tuple[str, Optional[bytes]]] = []  # (token, jpeg_bytes)

        if oeb_book is not None:
            manifest = getattr(oeb_book, "manifest", None)
            if manifest is not None:
                for item in manifest:
                    href = getattr(item, "href", None)
                    if not href:
                        continue
                    norm = posixpath.normpath(unquote(href).replace("\\", "/"))
                    self._href_to_item[norm] = item
                    self._basename_to_item.setdefault(posixpath.basename(norm), item)

    def register(self, src: str, base_href: str = "") -> str:
        """Register an image reference and return a temporary placeholder token."""
        clean_src = unquote(src.split("#", 1)[0].split("?", 1)[0]).replace("\\", "/")
        if base_href:
            base_dir = posixpath.dirname(unquote(base_href).replace("\\", "/"))
            resolved = posixpath.normpath(posixpath.join(base_dir, clean_src)) if base_dir else posixpath.normpath(clean_src)
        else:
            resolved = posixpath.normpath(clean_src)

        if resolved in self._resolved_to_token:
            return self._resolved_to_token[resolved]

        idx = len(self._ordered_entries) + 1
        token = f"__AOZORA_IMG_{idx}__"
        self._resolved_to_token[resolved] = token

        jpeg_bytes: Optional[bytes] = None
        item = self._href_to_item.get(resolved) or self._basename_to_item.get(posixpath.basename(resolved))
        if item is not None:
            raw = getattr(item, "data", None)
            if isinstance(raw, (bytes, bytearray)):
                media_type = getattr(item, "media_type", "") or ""
                jpeg_bytes = _to_jpeg_bytes(bytes(raw), media_type)

        self._ordered_entries.append((token, jpeg_bytes))
        return token

    def finalize(self, text: str) -> Tuple[str, Dict[str, bytes]]:
        """Replace placeholder tokens with final zero-filled `image/<prefix>_<num>.jpeg` paths."""
        total = len(self._ordered_entries)
        if total == 0:
            return (text, {})
        width = len(str(total))
        images: Dict[str, bytes] = {}
        final_text = text
        for idx, (token, jpeg_bytes) in enumerate(self._ordered_entries, start=1):
            relpath = f"image/{self._prefix}_{idx:0{width}d}.jpeg"
            final_text = final_text.replace(token, relpath)
            if jpeg_bytes is not None:
                images[relpath] = jpeg_bytes
        return (final_text, images)


class AozoraConverter:
    """Converts XHTML/HTML element trees (such as Calibre OEB spine items) to Aozora Bunko text."""

    def __init__(self, options: Optional[AozoraOptions] = None) -> None:
        self.options = options or AozoraOptions()

    def convert_oeb_package(self, oeb_book: object) -> AozoraPackage:
        """Convert a Calibre OEBBook instance to an AozoraPackage (.txt + image/*.jpeg)."""
        registry = _ImageRegistry(oeb_book)
        parts: List[str] = []

        if self.options.include_header:
            header = self._build_header(oeb_book)
            if header:
                parts.append(header)

        chapter_texts: List[str] = []
        for item in oeb_book.spine:
            data = item.data
            if data is None:
                continue
            item_href = getattr(item, "href", "") or ""
            text = self.convert_element(data, image_registry=registry, base_href=item_href)
            if text.strip():
                chapter_texts.append(text.strip())

        if chapter_texts:
            separator = "\n\n［＃改ページ］\n\n" if self.options.page_break else "\n\n"
            parts.append(separator.join(chapter_texts))

        result = "\n\n".join(parts).strip() + "\n"
        final_text, images = registry.finalize(result)
        return AozoraPackage(
            text=self._apply_newlines(final_text),
            images=images,
        )

    def convert_oeb(self, oeb_book: object) -> str:
        """Convert a Calibre OEBBook instance to an Aozora Bunko formatted string."""
        return self.convert_oeb_package(oeb_book).text

    def convert_html_string(self, html_str: str) -> str:
        """Convert a raw XHTML/HTML string to Aozora Bunko text (useful for testing)."""
        try:
            root = ET.fromstring(html_str)
        except ET.ParseError:
            root = ET.fromstring(f"<div>{html_str}</div>")
        reg = _ImageRegistry()
        text = self.convert_element(root, image_registry=reg).strip()
        text, _ = reg.finalize(text)
        if text:
            text += "\n"
        return self._apply_newlines(text)

    def convert_element(
        self,
        root: object,
        image_registry: Optional[_ImageRegistry] = None,
        base_href: str = "",
    ) -> str:
        """Convert an ElementTree / lxml element (e.g. <html> or <body>) to Aozora text."""
        reg = image_registry if image_registry is not None else _ImageRegistry()
        body = self._find_body(root)
        target = body if body is not None else root
        buf: List[str] = []
        self._walk(target, buf, reg, base_href)
        raw = "".join(buf)
        return self._cleanup_text(raw)

    def write_aozora_archive(
        self,
        package: AozoraPackage,
        output_path: object,
        txt_filename: str = "book.txt",
    ) -> None:
        """Write an AozoraPackage as a max-compressed .aozora ZIP archive containing <txt_filename> and image/*.jpeg."""
        encoded_txt = self.encode_text(package.text)
        with zipfile.ZipFile(
            output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
        ) as zf:
            zf.writestr(txt_filename, encoded_txt)
            for relpath, img_bytes in sorted(package.images.items()):
                zf.writestr(relpath, img_bytes)

    def _build_header(self, oeb_book: object) -> str:
        lines: List[str] = []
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

    def _last_char_context(self, buf: List[str]) -> str:
        for chunk in reversed(buf):
            if chunk:
                return chunk
        return ""

    def _walk(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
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
            self._handle_ruby(elem, buf, reg, base_href)
            return

        if tag == "img":
            self._handle_image(elem, buf, reg, base_href)
            return

        if tag == "svg":
            self._handle_svg(elem, buf, reg, base_href)
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._handle_heading(tag, elem, buf, reg, base_href)
            return

        if tag == "blockquote":
            self._handle_blockquote(elem, buf, reg, base_href)
            return

        if tag == "li":
            buf.append("\n・")
            self._walk_children(elem, buf, reg, base_href)
            buf.append("\n")
            return

        # Inline emphasis / bouten / bold
        if self.options.bouten_notes and _has_bouten_class(elem):
            inner = self._render_children(elem, reg, base_href).strip()
            if inner:
                buf.append(f"［＃傍点］{inner}［＃傍点終わり］")
            return

        if self.options.bold_notes and tag in ("strong", "b"):
            inner = self._render_children(elem, reg, base_href).strip()
            if inner:
                buf.append(f"［＃太字］{inner}［＃太字終わり］")
            return

        is_block = tag in _BLOCK_TAGS
        if is_block:
            buf.append("\n")

        self._walk_children(elem, buf, reg, base_href)

        if is_block:
            buf.append("\n")

    def _walk_children(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        if getattr(elem, "text", None):
            buf.append(_normalize_inline_ws(elem.text))
        for child in elem:
            self._walk(child, buf, reg, base_href)
            if getattr(child, "tail", None):
                buf.append(_normalize_inline_ws(child.tail))

    def _render_children(
        self,
        elem: object,
        reg: _ImageRegistry,
        base_href: str,
    ) -> str:
        sub: List[str] = []
        self._walk_children(elem, sub, reg, base_href)
        return "".join(sub)

    def _handle_ruby(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        """Handle <ruby> with either <rb>/<rt> pairs or direct text + <rt>."""
        pairs: List[Tuple[str, str]] = []
        current_base: List[str] = []

        if getattr(elem, "text", None):
            current_base.append(_normalize_inline_ws(elem.text))

        for child in elem:
            ctag = _local_name(getattr(child, "tag", ""))
            if ctag == "rp":
                pass
            elif ctag == "rb":
                current_base.append(self._render_children(child, reg, base_href))
            elif ctag == "rt":
                rt_text = self._render_children(child, reg, base_href)
                base_text = "".join(current_base)
                pairs.append((base_text, rt_text))
                current_base = []
            else:
                current_base.append(self._render_children(child, reg, base_href))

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

    def _handle_heading(
        self,
        tag: str,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        text = self._render_children(elem, reg, base_href).strip()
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

    def _handle_blockquote(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        inner = self._cleanup_text(self._render_children(elem, reg, base_href))
        if not inner:
            return
        buf.append(f"\n\n［＃ここから２字下げ］\n{inner}\n［＃ここで字下げ終わり］\n\n")

    def _handle_image(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        if not self.options.include_images:
            return
        src = elem.get("src") or ""
        alt = (elem.get("alt") or "").strip()
        relpath = reg.register(src, base_href) if src else ""
        if alt and relpath:
            buf.append(f"\n［＃{alt}（{relpath}）入る］\n")
        elif relpath:
            buf.append(f"\n［＃挿絵（{relpath}）入る］\n")
        elif alt:
            buf.append(f"\n［＃{alt}］\n")

    def _handle_svg(
        self,
        elem: object,
        buf: List[str],
        reg: _ImageRegistry,
        base_href: str,
    ) -> None:
        if not self.options.include_images:
            return
        for child in elem.iter():
            if _local_name(getattr(child, "tag", "")) == "image":
                href = (
                    child.get("{http://www.w3.org/1999/xlink}href")
                    or child.get("href")
                    or ""
                )
                if href:
                    relpath = reg.register(href, base_href)
                    buf.append(f"\n［＃挿絵（{relpath}）入る］\n")

    def _cleanup_text(self, text: str) -> str:
        """Normalize line endings and strip redundant spaces around newlines."""
        lines = text.split("\n")
        cleaned: List[str] = []
        for line in lines:
            line = re.sub(r"[ \t]+$", "", line)
            line = re.sub(r"^[ \t]+", "", line)
            cleaned.append(line)

        joined = "\n".join(cleaned)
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
            return text.encode("cp932", errors="replace")
        return text.encode(enc, errors="replace")
