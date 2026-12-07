"""Calibre OutputFormatPlugin for converting ebooks to Aozora Bunko format text."""

from __future__ import annotations

from calibre.customize.conversion import OptionRecommendation, OutputFormatPlugin


class AozoraOutput(OutputFormatPlugin):
    name = "Aozora Bunko Output"
    description = "Convert ebooks to Aozora Bunko format text (.aozora)"
    supported_platforms = ["windows", "osx", "linux"]
    author = "letwir"
    version = (1, 0, 0)
    minimum_calibre_version = (5, 0, 0)

    file_type = "aozora"
    commit_name = "aozora_output"

    options = {
        OptionRecommendation(
            name="aozora_encoding",
            recommended_value="utf-8",
            level=OptionRecommendation.LOW,
            choices=["utf-8", "utf-8-sig", "cp932", "shift_jis"],
            help="出力テキストの文字コードを指定します (デフォルト: utf-8)。"
            "従来の青空文庫リーダー向けには cp932 を選択してください。",
        ),
        OptionRecommendation(
            name="aozora_newline",
            recommended_value="system",
            level=OptionRecommendation.LOW,
            choices=["system", "crlf", "lf"],
            help="改行コードを指定します (デフォルト: system)。",
        ),
        OptionRecommendation(
            name="aozora_include_header",
            recommended_value=True,
            level=OptionRecommendation.LOW,
            help="先頭にタイトル・著者名・区切り線を含めます。",
        ),
        OptionRecommendation(
            name="aozora_heading_notes",
            recommended_value=True,
            level=OptionRecommendation.LOW,
            help="見出し (h1-h6) を［＃大見出し］等の青空文庫注記に変換します。",
        ),
        OptionRecommendation(
            name="aozora_page_break",
            recommended_value=True,
            level=OptionRecommendation.LOW,
            help="章・ファイル区切りに［＃改ページ］を挿入します。",
        ),
        OptionRecommendation(
            name="aozora_include_images",
            recommended_value=True,
            level=OptionRecommendation.LOW,
            help="画像を［＃挿絵（ファイル名）入る］注記として出力します。",
        ),
        OptionRecommendation(
            name="aozora_always_ruby_bar",
            recommended_value=False,
            level=OptionRecommendation.LOW,
            help="ルビの親文字の前に常に区切り記号「｜」を付けます。",
        ),
        OptionRecommendation(
            name="aozora_bold_notes",
            recommended_value=False,
            level=OptionRecommendation.LOW,
            help="太字 (strong/b) を［＃太字］注記に変換します。",
        ),
        OptionRecommendation(
            name="aozora_bouten_notes",
            recommended_value=True,
            level=OptionRecommendation.LOW,
            help="傍点スタイル・クラスを［＃傍点］注記に変換します。",
        ),
    }

    def convert(self, oeb_book, output_path, input_plugin, opts, log):
        import os
        from calibre_plugins.aozora_output.converter import (
            AozoraConverter,
            AozoraOptions,
            build_txt_filename,
        )

        options = AozoraOptions(
            encoding=getattr(opts, "aozora_encoding", "utf-8"),
            newline=getattr(opts, "aozora_newline", "system"),
            include_header=getattr(opts, "aozora_include_header", True),
            heading_notes=getattr(opts, "aozora_heading_notes", True),
            page_break=getattr(opts, "aozora_page_break", True),
            include_images=getattr(opts, "aozora_include_images", True),
            always_ruby_bar=getattr(opts, "aozora_always_ruby_bar", False),
            bold_notes=getattr(opts, "aozora_bold_notes", False),
            bouten_notes=getattr(opts, "aozora_bouten_notes", True),
        )

        log.info(
            "Converting to Aozora Bunko archive (.aozora, encoding=%s, newline=%s)...",
            options.encoding,
            options.newline,
        )
        converter = AozoraConverter(options)
        package = converter.convert_oeb_package(oeb_book)

        fallback_stem = "book"
        if isinstance(output_path, (str, os.PathLike)):
            stem = os.path.splitext(os.path.basename(os.fspath(output_path)))[0]
            if stem:
                fallback_stem = stem
        txt_filename = build_txt_filename(oeb_book, fallback_stem=fallback_stem)

        converter.write_aozora_archive(package, output_path, txt_filename=txt_filename)
        log.info(
            "Aozora Bunko archive written (%s + %d images).",
            txt_filename,
            len(package.images),
        )
