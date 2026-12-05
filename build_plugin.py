"""Build script to package the Aozora Bunko Output Calibre plugin into a ZIP file."""

from __future__ import annotations

import pathlib
import zipfile


ROOT = pathlib.Path(__file__).resolve().parent
PLUGIN_DIR = ROOT / "src" / "aozora_output"
BUILD_DIR = ROOT / "build"
OUTPUT_ZIP = BUILD_DIR / "aozora_output.zip"

INCLUDE_FILES = [
    "__init__.py",
    "converter.py",
    "plugin-import-name-aozora_output.txt",
]


def build() -> pathlib.Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename in INCLUDE_FILES:
            src = PLUGIN_DIR / filename
            if not src.exists():
                raise FileNotFoundError(f"Missing plugin file: {src}")
            zf.write(src, arcname=filename)
    return OUTPUT_ZIP


if __name__ == "__main__":
    zip_path = build()
    print(f"Built plugin package: {zip_path}")
