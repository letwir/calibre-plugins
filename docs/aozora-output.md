# Aozora Bunko Output プラグイン詳細ガイド

Calibre の変換出力フォーマットとして **青空文庫アーカイブ (`.aozora`)** を追加する `OutputFormatPlugin` です。

## `.aozora` ファイル形式

`.aozora` は **最高圧縮（DEFLATE level 9）の `.zip` ファイルを `.aozora` にリネームしたもの** で、以下の構成を持ちます。

```text
book.aozora (ZIP, compresslevel=9)
├── タイトル_巻数_著者.txt                 # 青空文庫形式テキスト（空の項目は省略）
└── image/
    ├── タイトル_巻数_01.jpeg              # 挿絵画像（JPEG へ統一・全体枚数に合わせたゼロ埋め）
    └── ...
```

テキスト内の挿絵注記はアーカイブ内の相対パス `image/タイトル_巻数_<ゼロ埋め連番>.jpeg` に対応します。

## 主な対応記法

| HTML / 構造 | 青空文庫形式出力 |
| --- | --- |
| `<ruby>漢字<rt>かんじ</rt></ruby>` | `漢字《かんじ》`（直前が漢字、または親文字に非漢字を含む場合は `｜漢字《かんじ》`） |
| `<ruby><rb>...</rb><rp>...</rp><rt>...</rt></ruby>` | `<rp>` を除去し青空ルビへ変換 |
| `<h1>` / `<h2>` / `<h3>`〜`<h6>` | `［＃大見出し］` / `［＃中見出し］` / `［＃小見出し］` |
| 章（spine）区切り | `［＃改ページ］` |
| `<hr>` | `［＃区切り線］` |
| `<img>` / `<svg><image>` | `［＃挿絵（image/ファイル名.jpeg）入る］`（`alt` がある場合は `［＃alt（image/ファイル名.jpeg）入る］`） |
| `<blockquote>` | `［＃ここから２字下げ］`〜`［＃ここで字下げ終わり］` |
| 傍点クラス・`text-emphasis` | `［＃傍点］`〜`［＃傍点終わり］` |
| `<strong>` / `<b>`（オプション有効時） | `［＃太字］`〜`［＃太字終わり］` |

## 変換オプション一覧

| オプション名 | デフォルト | 説明 |
| --- | --- | --- |
| `aozora_encoding` | `utf-8` | 出力文字コード（`utf-8`, `utf-8-sig`, `cp932`, `shift_jis`） |
| `aozora_newline` | `system` | 改行コード（`system`, `crlf`, `lf`） |
| `aozora_include_header` | `True` | 先頭にタイトル・著者名・区切り線を出力 |
| `aozora_heading_notes` | `True` | 見出しを青空文庫注記に変換 |
| `aozora_page_break` | `True` | 章区切りに `［＃改ページ］` を挿入 |
| `aozora_include_images` | `True` | 画像を挿絵注記として出力 |
| `aozora_always_ruby_bar` | `False` | ルビの親文字の前に常に `｜` を付与 |
| `aozora_bold_notes` | `False` | 太字を `［＃太字］` 注記に変換 |
| `aozora_bouten_notes` | `True` | 傍点を `［＃傍点］` 注記に変換 |

## インストール方法

### GUI からインストール
1. Calibre を起動し、**設定 → プラグイン → ファイルからプラグインを読み込む** を開く
2. `build/aozora_output.zip` を選択して追加
3. Calibre を再起動

### CLI からインストール
```powershell
calibre-customize -a build/aozora_output.zip
```

## 使い方

### GUI
1. 本を選択して **「本を変換」** をクリック
2. 右上の **出力フォーマット** で **`AOZORA`** を選択
3. 変換を実行

### CLI (`ebook-convert`)
```powershell
# デフォルト (UTF-8)
ebook-convert input.epub output.aozora

# Shift_JIS (CP932) + CRLF で出力
ebook-convert input.epub output.aozora --aozora-encoding cp932 --aozora-newline crlf
```

> 出力ファイルの中身はプレーンテキストです。必要に応じて拡張子を `.txt` に変更して青空文庫リーダーで開けます。
