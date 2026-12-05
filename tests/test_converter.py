"""Unit tests for the Aozora Bunko converter."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest
from types import SimpleNamespace
from xml.etree import ElementTree as ET

_CONVERTER_PATH = pathlib.Path(__file__).resolve().parents[1] / "src" / "aozora_output" / "converter.py"
_SPEC = importlib.util.spec_from_file_location("aozora_converter", _CONVERTER_PATH)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules["aozora_converter"] = _MOD
_SPEC.loader.exec_module(_MOD)
AozoraConverter = _MOD.AozoraConverter
AozoraOptions = _MOD.AozoraOptions


class TestAozoraConverter(unittest.TestCase):
    def test_basic_paragraph_and_ruby(self) -> None:
        html = (
            "<html><body>"
            "<p>これは<ruby>漢字<rt>かんじ</rt></ruby>のテストです。</p>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "これは漢字《かんじ》のテストです。\n")

    def test_ruby_preceded_by_kanji_adds_bar(self) -> None:
        html = (
            "<html><body>"
            "<p>日本語<ruby>漢字<rt>かんじ</rt></ruby>テスト</p>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "日本語｜漢字《かんじ》テスト\n")

    def test_ruby_non_kanji_base_adds_bar(self) -> None:
        html = (
            "<html><body>"
            "<p><ruby>カタカナ<rt>かたかな</rt></ruby>と<ruby>ABC<rt>えーびーしー</rt></ruby></p>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "｜カタカナ《かたかな》と｜ABC《えーびーしー》\n")

    def test_ruby_with_rp_and_rb(self) -> None:
        html = (
            "<html><body>"
            "<p><ruby><rb>吾輩</rb><rp>（</rp><rt>わがはい</rt><rp>）</rp></ruby>は猫である。</p>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "吾輩《わがはい》は猫である。\n")

    def test_always_ruby_bar_option(self) -> None:
        html = "<html><body><p>これは<ruby>漢字<rt>かんじ</rt></ruby></p></body></html>"
        conv = AozoraConverter(AozoraOptions(newline="lf", always_ruby_bar=True))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "これは｜漢字《かんじ》\n")

    def test_headings(self) -> None:
        html = (
            "<html><body>"
            "<h1>第一章</h1>"
            "<h2>第一節</h2>"
            "<h3>小見出し</h3>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertIn("［＃大見出し］第一章［＃大見出し終わり］", result)
        self.assertIn("［＃中見出し］第一節［＃中見出し終わり］", result)
        self.assertIn("［＃小見出し］小見出し［＃小見出し終わり］", result)

    def test_images_and_blockquote(self) -> None:
        html = (
            "<html><body>"
            '<img src="images/fig01.jpg" alt="挿絵テスト"/>'
            "<blockquote><p>引用文です。</p></blockquote>"
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_html_string(html)
        self.assertIn("［＃挿絵テスト（image/fig01.jpeg）入る］", result)
        self.assertIn("［＃ここから２字下げ］\n引用文です。\n［＃ここで字下げ終わり］", result)

    def test_aozora_archive_package_with_images(self) -> None:
        import io
        import zipfile

        fake_jpeg = b"\xff\xd8\xff\xe0\x00\x10JFIF"
        img_item = SimpleNamespace(
            href="images/cover.jpg",
            media_type="image/jpeg",
            data=fake_jpeg,
        )
        ch1 = SimpleNamespace(
            href="text/ch1.xhtml",
            data=ET.fromstring(
                '<html><body><p>本文</p><img src="../images/cover.jpg" alt="表紙"/></body></html>'
            ),
        )
        book = SimpleNamespace(
            metadata=SimpleNamespace(title=["テスト本"], creator=["著者"]),
            spine=[ch1],
            manifest=[img_item],
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        pkg = conv.convert_oeb_package(book)
        self.assertIn("［＃表紙（image/cover.jpeg）入る］", pkg.text)
        self.assertIn("image/cover.jpeg", pkg.images)
        self.assertEqual(pkg.images["image/cover.jpeg"], fake_jpeg)

        buf = io.BytesIO()
        conv.write_aozora_archive(pkg, buf, txt_filename="sample.txt")
        buf.seek(0)
        with zipfile.ZipFile(buf, "r") as zf:
            names = sorted(zf.namelist())
            self.assertEqual(names, ["image/cover.jpeg", "sample.txt"])
            self.assertIn("［＃表紙（image/cover.jpeg）入る］", zf.read("sample.txt").decode("utf-8"))
            self.assertEqual(zf.read("image/cover.jpeg"), fake_jpeg)

    def test_bouten_and_bold(self) -> None:
        html = (
            "<html><body>"
            '<p><span class="em-sesame">強調</span>と<strong>太字</strong></p>'
            "</body></html>"
        )
        conv = AozoraConverter(AozoraOptions(newline="lf", bold_notes=True))
        result = conv.convert_html_string(html)
        self.assertEqual(result, "［＃傍点］強調［＃傍点終わり］と［＃太字］太字［＃太字終わり］\n")

    def test_oeb_book_header_and_page_break(self) -> None:
        ch1 = SimpleNamespace(data=ET.fromstring("<html><body><p>第一章本文</p></body></html>"))
        ch2 = SimpleNamespace(data=ET.fromstring("<html><body><p>第二章本文</p></body></html>"))
        book = SimpleNamespace(
            metadata=SimpleNamespace(title=["吾輩は猫である"], creator=["夏目漱石"]),
            spine=[ch1, ch2],
        )
        conv = AozoraConverter(AozoraOptions(newline="lf"))
        result = conv.convert_oeb(book)
        self.assertTrue(result.startswith("吾輩は猫である\n夏目漱石\n\n---"))
        self.assertIn("第一章本文\n\n［＃改ページ］\n\n第二章本文", result)

    def test_encoding_utf8_and_cp932(self) -> None:
        conv_utf8 = AozoraConverter(AozoraOptions(encoding="utf-8", newline="lf"))
        self.assertEqual(conv_utf8.encode_text("漢字《かんじ》\n").decode("utf-8"), "漢字《かんじ》\n")

        conv_cp932 = AozoraConverter(AozoraOptions(encoding="cp932", newline="crlf"))
        encoded = conv_cp932.encode_text("漢字《かんじ》\r\n")
        self.assertEqual(encoded.decode("cp932"), "漢字《かんじ》\r\n")


if __name__ == "__main__":
    unittest.main()
