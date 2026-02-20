# 実装計画: Excel to Markdown コンバーター

**ブランチ**: `001-excel-to-markdown` | **日付**: 2026-02-20 | **仕様**: [spec.md](spec.md)
**入力**: 機能仕様書 `/specs/001-excel-to-markdown/spec.md`

## 概要

ExcelファイルをMarkdown形式に変換するツール。Markitdown（基本変換）＋ pandas（後処理）の2段階パイプラインでコアライブラリを構築し、CLIとWebインターフェース両方に公開する。Webフロントエンドは Svelte 5 + TypeScript + Svelte Material UI（SMUI）で構築し、Flask REST APIと連携する。

## 技術コンテキスト

**言語/バージョン**: Python 3.11+ (バックエンド), TypeScript 5.3+ (フロントエンド)
**主要依存関係**: Flask 3.0+, markitdown, pandas 2.0+, openpyxl 3.1+, Click 8.1+, flask-cors 4.0+ (バックエンド) / Svelte 5+, Svelte Material UI v8 (SMUI), Vite 5+ (フロントエンド)
**ストレージ**: ファイルベース（一時ファイルのみ、データベース不要）
**テスト**: pytest 7.4+ (バックエンド), Vitest (フロントエンド)
**対象プラットフォーム**: Web + CLI (Linux / Docker)
**プロジェクトタイプ**: web (Python バックエンド + Svelte フロントエンド + CLI)
**パフォーマンス目標**: 10シート・1000行を5秒以内に変換
**制約条件**: 最大50MB、モダンブラウザ対応（Chrome, Firefox, Safari, Edge 過去2年以内版）
**規模・範囲**: シングルユーザーツール（認証・マルチユーザー機能なし）

## 憲法チェック

*GATE: Phase 0 調査前に確認。Phase 1 設計後に再確認。*

| 原則 | ステータス | 確認事項 |
|------|-----------|---------|
| I. ライブラリファースト設計 | ✅ PASS | コアロジックは `src/xl2md/core/` に集約。Flask・Svelte・CLI に依存しない純粋なPythonライブラリとして実装 |
| II. CLI as Primary Interface | ✅ PASS | Click CLIを`src/xl2md/cli/`に実装。stdin/stdout/stderr・終了コード準拠 |
| III. TDD（必須） | ✅ PASS | テストを先に書く。Red→Green→Refactorサイクル厳守。例外なし |
| IV. 統合テスト | ✅ PASS | ファイルI/O（Excel→Markdown）・CLIコントラクト・Flask APIエンドポイントの統合テスト必須 |
| V. 日本語コミュニケーション | ✅ PASS | コメント・ドキュメント・コンソール出力・コミットメッセージすべて日本語。変数名・関数名は英語可 |
| VI. テキスト観測可能性 | ✅ PASS | Python `logging` モジュールで構造化ログ（DEBUG/INFO/WARN/ERROR）。Webエラーは日本語メッセージ |
| VII. セマンティックバージョニング | ✅ PASS | MAJOR.MINOR.PATCHに従う。破壊的変更はCHANGELOG.mdに文書化 |
| VIII. YAGNI・シンプルさ | ⚠️ JUSTIFIED | Svelte + TypeScript フロントエンドの追加は複雑さを増すが、FR-004（Webインターフェース要件）とユーザーストーリー2（P2）が明示的に要求。詳細は複雑さ追跡セクション参照 |

**Phase 1 設計後の再確認**: ✅ 全原則準拠

## プロジェクト構成

### ドキュメント（本機能）

```text
specs/001-excel-to-markdown/
├── plan.md              # このファイル (/speckit.plan コマンド出力)
├── research.md          # Phase 0 出力 (/speckit.plan コマンド)
├── data-model.md        # Phase 1 出力 (/speckit.plan コマンド)
├── quickstart.md        # Phase 1 出力 (/speckit.plan コマンド)
├── contracts/           # Phase 1 出力 (/speckit.plan コマンド)
│   └── api.yaml         # OpenAPI 3.0 仕様
└── tasks.md             # Phase 2 出力 (/speckit.tasks コマンド - /speckit.plan では作成しない)
```

### ソースコード（リポジトリルート）

```text
src/                        # Python ソースコード（バックエンド）
└── xl2md/                  # メインパッケージ（pip install xl2md でインストール可能）
    ├── __init__.py
    ├── __version__.py
    ├── core/               # コアライブラリ（Flask・CLI依存なし）
    │   ├── __init__.py
    │   ├── converter.py    # ExcelToMarkdownConverter（メインAPI）
    │   ├── processor.py    # PandasProcessor（データ加工）
    │   ├── cleaner.py      # WhitespaceCleaner（空白クリーンアップ）
    │   ├── validator.py    # FileValidator（バリデーション）
    │   └── exceptions.py   # XL2MDError 例外階層
    ├── web/                # Flask Webアプリ
    │   ├── __init__.py
    │   ├── app.py          # create_app() ファクトリ
    │   ├── config.py       # Config クラス（開発/本番）
    │   ├── errors.py       # Flask エラーハンドラ（APIError階層）
    │   └── api/            # REST API Blueprint
    │       ├── __init__.py
    │       └── routes.py   # POST /api/convert, GET /health
    └── cli/                # Click CLI インターフェース
        ├── __init__.py
        └── main.py         # xl2md コマンド（convert, web サブコマンド）

frontend/                   # Svelte + TypeScript フロントエンド
├── src/
│   ├── App.svelte          # メインコンポーネント
│   ├── lib/
│   │   └── api.ts          # FlaskバックエンドAPIクライアント
│   └── components/
│       ├── FileUpload.svelte    # ファイルアップロードUI（SMUI + ドラッグ&ドロップ）
│       ├── ProgressBar.svelte   # アップロード/変換進捗（@smui/linear-progress）
│       └── Notification.svelte  # 成功/エラー通知（@smui/snackbar）
├── tests/
│   └── FileUpload.test.ts  # コンポーネントテスト
├── package.json
├── vite.config.ts
└── tsconfig.json

tests/                      # テストスイート（Python）
├── contract/               # ライブラリAPIとCLIコントラクトテスト
│   ├── test_core_api.py
│   └── test_cli_interface.py
├── integration/            # エンドツーエンド変換テスト
│   ├── test_excel_to_markdown.py
│   ├── test_web_api.py
│   └── fixtures/
│       ├── simple.xlsx
│       ├── multi_sheet.xlsx
│       ├── large.xlsx
│       └── merged_cells.xlsx
├── unit/                   # ユニットテスト
│   ├── test_converter.py
│   ├── test_cleaner.py
│   └── test_validator.py
└── performance/            # パフォーマンステスト
    └── test_large_files.py
```

**構成の決定**: Option 2（Webアプリケーション）を選択。Pythonコードは既存の`src/xl2md/`レイアウトを維持し、`frontend/`をリポジトリルートに追加。CLIは独立したサービスとして`src/xl2md/cli/`に配置。

## 複雑さ追跡

| 違反 | 必要な理由 | よりシンプルな代替案を却下した理由 |
|------|----------|----------------------------------|
| Svelte + TypeScript フロントエンドの追加（VIII. YAGNI） | FR-004（Webインターフェース要件）とユーザーストーリー2（P2）が明示的にWebUIを要求。ユーザー入力でSvelte + TypeScript + Material UIが指定された | FlaskのJinja2テンプレートのみのHTMLフォームでも機能するが、型安全性・コンポーネント分離・リアクティブUIが欠如する。SMUIによるMaterial Designは一貫したUXを提供する |
