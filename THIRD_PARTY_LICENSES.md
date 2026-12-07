# Third-Party Licenses and Upstream Attributions

本リポジトリに含まれるフォーク／改変プラグインおよびサードパーティ由来コードの一次リポジトリ・著作権表記・ライセンス・改変履歴の一覧です（最終監査日: 2026-12-08）。

## ライセンス全体方針と適合性（GPL-3.0 / Apache-2.0 / MIT 等）

- **リポジトリ全体のライセンス**: **GNU General Public License v3.0 (GPL-3.0)** — 全文はルート [LICENSE](LICENSE) を参照してください。
- **他ライセンスとの両立性・適合方針**:
  - **Apache-2.0 → GPL-3.0（適合・一方向両立）**: Free Software Foundation（FSF）の見解に基づき、Apache-2.0 コードを GPL-3.0 作品へ組み込むことは両立します。Apache-2.0 §4(a)–(c) に適合するため、公式全文を [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt) に同梱し、原著作権表記を保持したうえで改変ファイルを以下に明示しています。
  - **MIT / BSD / ISC について**: 2026-12-08 時点で `src/`・`tests/`・`docs/` および `build/*.zip` 内の全ソースを監査した結果、**同梱されている MIT / BSD / ISC ライセンスのサードパーティコードはありません**（MIT は未同梱の外部 CLI `oxipng` のみ）。将来 MIT / BSD / ISC 由来コードを取り込む場合は、GPL-3.0 と両立するため、原著作権表示・許諾表示を保持したうえで本ファイルおよび `LICENSES/` へ追記してください。
  - **GPL-3.0 §4・§5 適合**: 改変した GPL-3.0 プラグインについては、原著作権表示を保持し、本ファイルにて改変日付と改変概要を明示しています。

---

## フォーク・改変プラグイン一覧

### 1. CBZ Output (`src/cbz_output/`, `build/calibre-CBZ-Output.zip`)
- **フォーク元リポジトリ**: https://github.com/huyumars/calibre-cbz-convertor
- **原作者 / 著作権**: `Mars, Hu` (`huyumars`)
  - ソース内ヘッダ記載: `Mars, Hu, Modified by RaspNAS, letwir` / `__copyright__ = 'Mars, Hu, (2025) letwir'`
- **ライセンス**: **GNU General Public License v3.0 (GPL-3.0)**（[LICENSE](LICENSE) / `src/cbz_output/LICENSE`）
- **主な改変履歴**:
  - 2025: 初期カスタム（ZIP 最大圧縮・`oxipng`/`jpegtran` 呼出追加）
  - 2026-12-06: 画像最適化の完全可逆化（`oxipng -o max --strip safe`・`--force` 除去、`jpegtran -copy all -optimize`＋別一時ファイル出力による 0 バイト破損防止）、`shell=False`・`timeout`・`with ZipFile` 化、SVG 除外・表紙名衝突回避
  - 2026-12-08: EPUB/OEB 構造（`oeb_book.guide['cover']` / `metadata.cover` ＋ `oeb_book.spine` 文書順）に基づくページソート実装（非 `spine` 入力時のみファイル名ソートへフォールバック）

### 2. Modify ePub (`build/Modify ePub.zip`)
- **フォーク元リポジトリ**: https://github.com/kiwidude68/calibre_plugins
  - Wiki: https://github.com/kiwidude68/calibre_plugins/wiki/Modify-ePub
  - MobileRead スレッド: https://www.mobileread.com/forums/showthread.php?t=154371
- **原作者 / 著作権**: `Copyright 2011, Grant Drake`（寄与者: `Robert L. Hood`, `Leigh Parry`, `Charles Haley`）
- **ベースバージョン**: `1.8.8`
- **ライセンス**: **GNU General Public License v3.0 (GPL-3.0)**（[LICENSE](LICENSE)）
- **主な改変履歴**:
  - 2025-12-31: 標準 `zipfile` による `ZIP_DEFLATED, compresslevel=9` 圧縮化
  - 2026-12-06: EPUB OCF 仕様準拠のため `mimetype` へ `compress_type=ZIP_STORED` を明示、誤同梱の二重 `Modify ePub.zip` を除去、`covers.py` の表紙リサイズ時非可逆 `img.export('jpeg')` を廃止して PNG/JPEG 原バイト列と形式別拡張子を可逆保持、Windows CP932 対策の `encoding='utf-8'` 明示、`is_drm_encrypted()` パス誤り修正、`'application/octest-stream'` タイポ修正

### 3. Embed Comic Metadata (`build/EmbedComicMetadata.zip`)
- **フォーク元リポジトリ**: https://github.com/dickloraine/EmbedComicMetadata
- **原作者 / 著作権**: `Copyright 2015, dloraine` (`dickloraine`)
- **ベースバージョン**: `1.6.7`
- **ライセンス**: **GNU General Public License v3.0 (GPL-3.0)**（[LICENSE](LICENSE)、および ZIP 内 `LICENSE.md` に全文同梱）
- **主な改変履歴**:
  - 2026-12-06: `safe_delete()` の PKZIP UTF-8 フラグ誤り（`0x16` → `0x800`）修正、本未選択時・表紙なし時クラッシュ修正、単ページ CBZ の画像サイズ取得フォールバック、`co.webLink` 空チェック、`with ZipFile` 化
  - 2026-12-08: `main.py` の `ComicMetadata` 遅延インポート化による循環インポート解消
- **内包サードパーティコード（Apache-2.0）**:
  - **ComicTagger**（`comicinfoxml.py`, `comicbookinfo.py`, `genericmetadata.py`）
    - リポジトリ: https://github.com/comictagger/comictagger （旧 Google Code: https://code.google.com/p/comictagger/）
    - 著作権: `Copyright 2012-2014 Anthony Beville`
    - ライセンス: **Apache License, Version 2.0 (Apache-2.0)** — 全文: [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
    - Apache-2.0 §4(b) 改変明示:
      - `comicbookinfo.py`（2026-12-06 改変）: `metadataFromString()` / `validateString()` の Python 3 `str`/`bytes` 両対応および非 dict JSON ガードを追加（`comicinfoxml.py`, `genericmetadata.py` は原コード未改変、3 ファイルとも原著作権・ライセンスヘッダを保持）

---

## 本リポジトリ独自プラグイン（フォーク元なし）

| プラグイン | パス | 作者 / 著作権 | ライセンス |
| :--- | :--- | :--- | :--- |
| **Aozora Bunko Output** | `src/aozora_output/`, `build/aozora_output.zip` | `letwir` | **GPL-3.0**（ルート [LICENSE](LICENSE) 準拠） |
| **Normalize Fullwidth** | `build/calibre-normalize-etc.zip` | `letwir, ChatGPT-5` (`Copyright 2025, letwir`) | **GPL-3.0**（[LICENSE](LICENSE) / `normalize.py` `__license__ = 'GPL v3'`） |

---

## 外部ランタイム依存ツール（本リポジトリには未同梱）

`CBZ Output` プラグインが実行時に PATH から呼び出す外部ツールであり、本リポジトリにはバイナリ・ソースともに同梱していません。

| ツール | 一次リポジトリ / 配布元 | ライセンス | 備考 |
| :--- | :--- | :--- | :--- |
| **Oxipng** | https://github.com/shssoichiro/oxipng | **MIT License** | PNG 可逆最適化 CLI（`oxipng -o max --strip safe`） |
| **jpegtran (IJG)** | https://jpegclub.org/jpegtran/ | **IJG License** | JPEG 可逆最適化 CLI（`jpegtran -copy all -optimize`） |
| **Calibre** | https://github.com/kovidgoyal/calibre | **GPL-3.0** | プラグイン実行ホスト |
