# calibre-plugins

Calibre 向けのカスタムプラグイン集です。

## ディレクトリ構成

- `src/aozora_output/` — 青空文庫形式テキスト出力プラグインのソースコード
- `build/` — ビルド済みプラグイン ZIP（`build/aozora_output.zip`）
- `docs/` — 詳細ドキュメント（人間向け・LLM 向け）
- `tests/` — ユニットテスト
- `build_plugin.py` — プラグイン ZIP ビルドスクリプト
- `LICENSE` — 本リポジトリのライセンス全文（GNU General Public License v3.0）
- `LICENSES/Apache-2.0.txt` — 内包サードパーティコード（ComicTagger）向け Apache License 2.0 全文
- `THIRD_PARTY_LICENSES.md` — フォーク元リポジトリ・サードパーティライセンス表記および改変履歴

## ライセンス・フォーク元表記

- 本リポジトリは **GNU General Public License v3.0 (GPL-3.0)**（[LICENSE](LICENSE)）の下で提供されます。
- フォーク元リポジトリ一覧（URL・ライセンス・概要の人間向けまとめ）は [docs/upstream-forks.md](docs/upstream-forks.md) を参照してください。
- 詳細な著作権表記・改変履歴・Apache-2.0 等のライセンス適合要件は [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) を参照してください。

## 収録プラグイン

### Aozora Bunko Output (`aozora_output`)
Calibre の「本を変換」パイプラインに **青空文庫形式テキスト (`.aozora`)** 出力フォーマットを追加します。

- インストール手順・変換オプション・対応記法の詳細は [docs/aozora-output.md](docs/aozora-output.md) を参照してください。
- LLM / エージェント向けの簡潔な仕様は [README-forLLM.md](README-forLLM.md) を参照してください。

## クイックスタート

```powershell
# テスト実行
python -m unittest discover -s tests -v

# プラグインビルド (build/aozora_output.zip を生成)
python build_plugin.py

# Calibre にインストール
calibre-customize -a build/aozora_output.zip
```
