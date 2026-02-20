# xl2md 開発ガイドライン

## 言語ルール
- チャットの応答は常に日本語で行ってください
- Markdownやソースコードのコメント等、自然言語で記述できるところは日本語としてください

## 使用技術
- Python 3.11+ (001-excel-to-markdown)
- markitdown（Excel変換）、pandas（データ処理）、openpyxl（Excelバックエンド）(001-excel-to-markdown)
- Flask（Webフレームワーク）、Click（CLIフレームワーク）(001-excel-to-markdown)
- Docker + docker-compose（開発環境）(001-excel-to-markdown)
- ファイルベースストレージ（データベース不要）(001-excel-to-markdown)
- Python 3.11+（バックエンド）、TypeScript 5.3+（フロントエンド）+ Flask 3.0+、markitdown、pandas 2.0+、openpyxl 3.1+、Click 8.1+、flask-cors 4.0+（バックエンド）/ Svelte 5+、Svelte Material UI v8 (SMUI)、Vite 5+（フロントエンド）(001-excel-to-markdown)
- ファイルベース（一時ファイルのみ、データベース不要）(001-excel-to-markdown)

## プロジェクト構成

```text
src/
tests/
```

## コマンド

# コマンドを追加する

## コードスタイル

: 標準的な慣習に従う

## 最近の変更
- 001-excel-to-markdown: Python 3.11+（バックエンド）、TypeScript 5.3+（フロントエンド）+ Flask 3.0+、markitdown、pandas 2.0+、openpyxl 3.1+、Click 8.1+、flask-cors 4.0+（バックエンド）/ Svelte 5+、Svelte Material UI v8 (SMUI)、Vite 5+（フロントエンド）を追加
- 001-excel-to-markdown: Docker + docker-compose を主要開発環境として追加 (2026-02-18)
- 001-excel-to-markdown: 技術スタック確定 - Python 3.11+、markitdown/pandas/openpyxl、Flask、Click (2026-02-17)

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
