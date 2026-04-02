# CHANGELOG

このファイルはプロジェクトの主要な変更を記録します。

形式は [Keep a Changelog](https://keepachangelog.com/ja/1.0.0/) に準拠し、
バージョン管理は [セマンティックバージョニング](https://semver.org/lang/ja/) に従います。

---

## [Unreleased]

---

## [0.1.0] - 2026-02-25

### 追加

#### コアライブラリ（src/xl2md/core/）

- **ExcelToMarkdownConverter** (`converter.py`)
  - Markitdown（基本変換）+ pandas（後処理）の2段階パイプライン
  - 複数シートを1つのMarkdownドキュメントに統合（FR-010）
  - `clean_whitespace`, `max_empty_rows`, `aggressive_cleanup` オプション
  - `convert_file()` と `convert_string()` の2つの公開API

- **PandasProcessor** (`processor.py`)
  - pandas を使ったExcel全シートの読み込みとMarkdownテーブル生成
  - 完全に空の行・列の削除（FR-005/FR-006）
  - 空白セルの左詰め（`aggressive_cleanup=True` 時 / FR-023）
  - `left_justify_rows()` メソッド

- **WhitespaceCleaner** (`cleaner.py`)
  - 連続空行の圧縮（`max_empty_rows` パラメータで閾値制御 / FR-005）
  - 行末空白の削除
  - 複数スペースの正規化（FR-007）
  - Markdownテーブルセル内の `|` エスケープ（FR-009）
  - openpyxl結合セル情報の取得・処理（FR-022）
    - `get_merged_cells_info()` 静的メソッド
    - `count_merged_cells_processed()` 静的メソッド
    - `process_worksheet()` 静的メソッド

- **FileValidator** (`validator.py`)
  - ファイル存在確認
  - .xlsx形式チェック（FR-001/FR-016）
  - 50MBサイズ上限チェック（FR-015）
  - パスワード保護検出（FR-019）

- **例外階層** (`exceptions.py`)
  - `XL2MDError`（基底）
  - `FileNotFoundError`, `InvalidExcelFileError`, `FileSizeExceededError`
  - `ProtectedFileError`, `ConversionError`
  - 全例外に日本語メッセージ

- **データモデル** (`models.py`)
  - `ExcelFile`, `Worksheet`, `Cell`, `CellDataType`
  - `MarkdownDocument`, `MarkdownSection`
  - `ConversionJob`, `ConversionPipeline`, `PipelineStage`
  - `ConversionStats`（`merged_cells_processed` 含む）

#### CLIインターフェース（src/xl2md/cli/）

- `xl2md convert` コマンド（FR-003）
  - `--output/-o`: 出力ファイルパス指定
  - `--verbose/-v`: 詳細ログ表示
  - `--json`: JSON形式での結果出力
  - `--no-clean-whitespace`: 空白クリーンアップ無効化
  - `--max-empty-rows`: 最大連続空行数の設定
  - `--aggressive-cleanup`: 高度なクリーンアップ有効化

- `xl2md web` コマンド（FR-004）
  - `--host`, `--port`, `--debug` オプション

#### Webインターフェース（src/xl2md/web/）

- Flask 3.0+ Webアプリケーション（`create_app()` ファクトリパターン）
- REST API Blueprint（`/api` プレフィックス）
  - `POST /api/convert`: ファイルアップロード → Markdown変換・ダウンロード
  - `GET /health`: ヘルスチェック
- flask-cors 4.0+ による CORS設定（開発: localhost:5173 許可）
- Config クラス（DevelopmentConfig / ProductionConfig）
- JSON形式エラーレスポンス（`APIError` 階層）

#### Svelteフロントエンド（frontend/）

- Svelte 5 + TypeScript 5.3+ + Vite 5+
- Svelte Material UI v8（SMUI）コンポーネント
- `FileUpload.svelte`: ドラッグ&ドロップ / クリック選択
- `ProgressBar.svelte`: アップロード進捗（0-100%）表示
- `Notification.svelte`: 成功・エラー通知（日本語）
- `App.svelte`: 状態管理（idle → uploading → converting → completed/error）
- `api.ts`: XHRを使ったアップロード進捗対応APIクライアント
- `types.ts`: TypeScript型定義（`ErrorCode`, `APIError`, `UploadState`等）

#### テスト

- **ユニットテスト** (`tests/unit/`): validator, converter, cleaner, cleaner_advanced
- **統合テスト** (`tests/integration/`): Excel→Markdown変換, Web API, 空白クリーンアップ
- **コントラクトテスト** (`tests/contract/`): コアAPI, CLIインターフェース, Web API
- **パフォーマンステスト** (`tests/performance/`): 大規模ファイル変換（SC-001）
- テストフィクスチャ: `simple.xlsx`, `multi_sheet.xlsx`, `with_whitespace.xlsx`, `large.xlsx`, `merged_cells.xlsx`, `blank_cells.xlsx`

#### インフラ・設定

- Docker + docker-compose（開発・本番環境）
- GitHub Actions CI（pytest, black, flake8, mypy, npm build, Docker build）
- pytest設定（`pytest.ini`）、カバレッジ設定

#### ドキュメント

- `README.md`: 使用方法、Docker起動手順、開発方法
- `docs/api.md`: Python APIリファレンス
- `docs/cli.md`: CLIオプション完全リファレンス

### 技術スタック

**バックエンド**: Python 3.11+, Flask 3.0+, markitdown, pandas 2.0+, openpyxl 3.1+, Click 8.1+, flask-cors 4.0+

**フロントエンド**: Svelte 5+, TypeScript 5.3+, Vite 5+, Svelte Material UI v8

**インフラ**: Docker, docker-compose, GitHub Actions

---

[Unreleased]: https://github.com/user/xl2md/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/user/xl2md/releases/tag/v0.1.0
