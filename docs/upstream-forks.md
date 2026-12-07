# フォーク元リポジトリ一覧

本リポジトリに含まれるフォーク／改変プラグイン、およびプラグイン内に同梱されているサードパーティコードのフォーク元 URL・ライセンス・概要をまとめた人間向けリファレンスです。

> 詳細な著作権表記・改変履歴・ライセンス適合要件については [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md) およびルート [LICENSE](../LICENSE) を参照してください。

---

## 一覧表

| プラグイン / コンポーネント | フォーク元 URL | ライセンス | 概要 |
| :--- | :--- | :--- | :--- |
| **CBZ Output** (`src/cbz_output/`, `build/calibre-CBZ-Output.zip`) | https://github.com/huyumars/calibre-cbz-convertor | **GPL-3.0**（[全文](../LICENSE)） | Calibre の変換出力として電子書籍（EPUB/AZW3/KFX 等）の画像を `.cbz` へ書き出すプラグイン。本リポジトリ版では OEB `spine`/表紙読み順ソートと完全可逆最適化（`oxipng --strip safe` / `jpegtran -copy all -optimize`）を実装。 |
| **Modify ePub** (`build/Modify ePub.zip`) | https://github.com/kiwidude68/calibre_plugins | **GPL-3.0**（[全文](../LICENSE)） | 再変換を行わず EPUB のクリーンアップや表紙・メタデータ更新を行うプラグイン（Grant Drake 作・v1.8.8 ベース）。本リポジトリ版では最大圧縮＋`mimetype` 無圧縮（EPUB OCF 準拠）、表紙 PNG/JPEG の無劣化保持、Windows UTF-8 対応、DRM パス修正を反映。 |
| **Embed Comic Metadata** (`build/EmbedComicMetadata.zip`) | https://github.com/dickloraine/EmbedComicMetadata | **GPL-3.0**（[全文](../LICENSE)） | Calibre の書誌情報を CBZ（`ComicInfo.xml` / ZIP コメント）へ埋め込み・双方向取り込みするプラグイン（dloraine 作・v1.6.7 ベース）。本リポジトリ版では ZIP UTF-8 フラグ修正（`0x800`）、Python 3 CBR 対応、循環インポート解消、未選択・表紙なしガードを反映。 |
| └ **ComicTagger**（`EmbedComicMetadata` 内包コード） | https://github.com/comictagger/comictagger | **Apache-2.0**（[全文](../LICENSES/Apache-2.0.txt)） | `EmbedComicMetadata` が `ComicInfo.xml` / ComicBookInfo メタデータ読み書きに利用している Anthony Beville 氏のライブラリコード（`comicinfoxml.py`, `comicbookinfo.py`, `genericmetadata.py`）。GPL-3.0 と一方向両立。 |

---

## 各フォーク元の補足

### 1. CBZ Output
- **フォーク元**: [huyumars/calibre-cbz-convertor](https://github.com/huyumars/calibre-cbz-convertor)（原作者: Mars, Hu / ソース内中間改変クレジット: RaspNAS）
- **ライセンス**: GNU General Public License v3.0 (GPL-3.0)
- **概要**: Calibre 標準にない CBZ 出力フォーマットを追加する変換出力プラグインです。本リポジトリでは EPUB/AZW3 内部の `spine`・`guide['cover']` に基づくページ順ソートと、色プロファイルや EXIF 向き情報を損なわない完全可逆画像最適化へ改修しています。

### 2. Modify ePub
- **フォーク元**: [kiwidude68/calibre_plugins](https://github.com/kiwidude68/calibre_plugins)（[Wiki](https://github.com/kiwidude68/calibre_plugins/wiki/Modify-ePub) / [MobileRead スレッド](https://www.mobileread.com/forums/showthread.php?t=154371)）
- **ライセンス**: GNU General Public License v3.0 (GPL-3.0)
- **概要**: EPUB ファイルを再変換せずに表紙差し替え、UTF-8 化、不要ファイル除去、メタデータ反映などを行える GUI プラグインです。本リポジトリでは `mimetype` 無圧縮の維持と表紙画像の非可逆 JPEG 再エンコード廃止、Windows 環境の文字化け防止などの不具合修正を行っています。

### 3. Embed Comic Metadata（＋内包 ComicTagger）
- **フォーク元**: [dickloraine/EmbedComicMetadata](https://github.com/dickloraine/EmbedComicMetadata)
- **内包コード元**: [comictagger/comictagger](https://github.com/comictagger/comictagger)（旧 URL: https://code.google.com/p/comictagger/）
- **ライセンス**: 本体 **GPL-3.0** ／ 内包 ComicTagger 部分 **Apache-2.0**（[LICENSES/Apache-2.0.txt](../LICENSES/Apache-2.0.txt)）
- **概要**: コミックアーカイブ（CBZ/CBR）と Calibre ライブラリ間で `ComicInfo.xml` や ZIP コメント形式（ComicBookInfo）の書誌情報・ページ数・表紙を相互反映する GUI プラグインです。本リポジトリでは日本語ファイル名を含む CBZ 破損（UTF-8 ビット誤り）や Python 3 環境の実行エラーを修正しています。

---

## 参考：本リポジトリ独自プラグイン（フォーク元なし）

- **Aozora Bunko Output** (`src/aozora_output/`): 青空文庫形式テキスト（`.aozora`）出力プラグイン（GPL-3.0）
- **Calibre Normalize Etc** (`src/calibre_normalize_etc/`): タイトル・著者・シリーズ名の正規化プラグイン（GPL-3.0）
