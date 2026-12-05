# aozora_output Technical Reference (for LLM)

## Plugin Metadata
- Class: `AozoraOutput(OutputFormatPlugin)` in `src/aozora_output/__init__.py`
- `name`: `"Aozora Bunko Output"`
- `file_type`: `"aozora"` (does not conflict with built-in `txt` output plugin)
- `commit_name`: `"aozora_output"`
- `minimum_calibre_version`: `(5, 0, 0)` (verified on Calibre 9.19.0 / Python 3.14)
- Multi-file import marker: `src/aozora_output/plugin-import-name-aozora_output.txt` (imported as `calibre_plugins.aozora_output`)

## Core Engine (`src/aozora_output/converter.py`)
- `AozoraOptions` (dataclass):
  - `encoding: str = "utf-8"` (`utf-8`, `utf-8-sig`, `cp932`, `shift_jis`)
  - `newline: str = "system"` (`system`, `crlf`, `lf`)
  - `include_header: bool = True`
  - `heading_notes: bool = True`
  - `page_break: bool = True`
  - `include_images: bool = True`
  - `always_ruby_bar: bool = False`
  - `bold_notes: bool = False`
  - `bouten_notes: bool = True`
- `AozoraConverter`:
  - `convert_oeb(oeb_book) -> str`: iterates `oeb_book.spine`, builds optional metadata header, joins chapters with `［＃改ページ］` if `page_break=True`.
  - `convert_html_string(html_str) -> str`: standalone XHTML/HTML helper used by unit tests.
  - `encode_text(text) -> bytes`: maps `shift_jis`/`sjis`/`cp932` to `cp932` with `errors="replace"`.

## Conversion Rules
- Ruby: smart `｜` insertion when `always_ruby_bar=True`, base has non-Kanji characters, or preceding character is Kanji. `<rp>` is ignored.
- Headings: `h1` -> `［＃大見出し］`, `h2` -> `［＃中見出し］`, `h3..h6` -> `［＃小見出し］`.
- Images: `<img>` / `<svg><image>` -> `［＃挿絵（basename）入る］` (or `［＃alt（basename）入る］`).
- Blockquote: `［＃ここから２字下げ］` ... `［＃ここで字下げ終わり］`.
- Bouten: class matching `bouten|sesame|em-dot|em-sesame|kenten` or `text-emphasis` inline style -> `［＃傍点］...［＃傍点終わり］`.

## Build & Verification
- Build ZIP: `python build_plugin.py` -> `build/aozora_output.zip`
- Unit tests: `python -m unittest discover -s tests -v`
- Calibre load check: `calibre-debug -c "import sys; sys.path.insert(0, 'src'); from aozora_output import AozoraOutput; print(AozoraOutput(None).file_type)"`
