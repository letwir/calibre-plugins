@meta=text/POLYGLYPH×SIGMA/1
@scope=calibre-plugins/docs/aozora-output-forLLM
@codec=inline-emoji-vars

🔌=AozoraOutput(OutputFormatPlugin)
📄=src/aozora_output/__init__.py
⚙=src/aozora_output/converter.py
🏷=src/aozora_output/plugin-import-name-aozora_output.txt
🗜=build/aozora_output.zip
🧪=tests/test_converter.py
🔤=AozoraOptions
🔄=AozoraConverter

# 🔌 Plugin Meta (📄)
name="Aozora Bunko Output" | file_type="aozora"(¬conflict:txt) | commit_name="aozora_output" | min_calibre=(5,0,0) | verified=Calibre9.19.0/Py3.14
🏷⇒import-as:`calibre_plugins.aozora_output`

# 🔤 Options (⚙)
📝enc=`encoding:"utf-8"`∈{utf-8,utf-8-sig,cp932,shift_jis}
↩nl=`newline:"system"`∈{system,crlf,lf}
🏷hdr=`include_header:True`
📰hd=`heading_notes:True`
📃pb=`page_break:True`
🖼img=`include_images:True`
📏bar=`always_ruby_bar:False`
💪bld=`bold_notes:False`
✨btn=`bouten_notes:True`

# 🔄 Engine (⚙)
• `build_txt_filename(oeb)→str`: `{title}_{volume}_{author}.txt`(omit empty parts; fallback `<stem>.txt`)
• `convert_oeb_package(oeb_book)→AozoraPackage(text, images)`: [🏷hdr⇒title+creator+`---`] + spine-walk + (📃pb⇒`［＃改ページ］`) + manifest-images→`image/{title}_{volume}_{idx:0{len(str(total))}d}.jpeg`(JPEG pass-through ∨ Pillow→RGB JPEG q=90)
• `write_aozora_archive(pkg, out, txt_filename)`: ZIP(DEFLATE, compresslevel=9) renamed `.aozora` containing `{<title>_<volume>_<author>.txt, image/*.jpeg}`
• `convert_html_string(html)→str`: standalone XHTML/HTML entry(for 🧪)
• `encode_text(text)→bytes`: {shift_jis,sjis,cp932}→cp932(errors="replace"); else 📝enc(errors="replace")

# 📐 Transform Rules
💎ruby(`<ruby>/<rb>/<rt>/<rp>`): drop `<rp>`; insert `｜` iff (📏bar ∨ ¬kanji-only(base) ∨ ends-kanji(prev))⇒`[｜]base《rt》`
📰head: `h1`→`［＃大見出し］` | `h2`→`［＃中見出し］` | `h3..h6`→`［＃小見出し］`
🖼media: `<img>`/`<svg><image>`→`［＃{alt|挿絵}（image/{title}_{volume}_{idx:0Wd}.jpeg）入る］`(W=len(str(total)))
💬quote: `<blockquote>`→`［＃ここから２字下げ］...［＃ここで字下げ終わり］`
✨em: class∈{bouten,sesame,em-dot,em-sesame,kenten} ∨ style∋`text-emphasis`⇒`［＃傍点］...［＃傍点終わり］`; 💪bld∧(`strong`|`b`)⇒`［＃太字］...［＃太字終わり］`
➖hr: `<hr>`→`［＃区切り線］`

# ✅ Verify
🛠=`python build_plugin.py`→🗜
🧪=`python -m unittest discover -s tests -v`
🔎=`calibre-debug -c "import sys; sys.path.insert(0, 'src'); from aozora_output import AozoraOutput; print(AozoraOutput(None).file_type)"`
