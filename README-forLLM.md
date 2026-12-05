@meta=text/POLYGLYPH×SIGMA/1
@scope=calibre-plugins/README-forLLM
@codec=inline-emoji-vars

📦=calibre-plugins
📁=src/aozora_output/
🗜=build/aozora_output.zip
🛠=build_plugin.py
🧪=tests/test_converter.py
📘=docs/aozora-output-forLLM.md
📙=docs/aozora-output.md
🔌=OutputFormatPlugin(file_type="aozora")

# 📦 Overview
📦:=Calibre custom plugins repo.
📁⇒🔌(ebook→`.aozora`=ZIP[lvl=9]{`<stem>.txt`, `image/*.jpeg`}); 🛠:📁→🗜; 🧪:unit-test(📁/converter.py, stdlib-only, ¬calibre-req).

# 🧭 Docs
LLM-spec⇒📘; Human-guide⇒📙.

# ⚡ Commands
🧪run=`python -m unittest discover -s tests -v`
🛠run=`python build_plugin.py`→🗜
📲install=`calibre-customize -a build/aozora_output.zip`
