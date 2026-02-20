# Tasks: Excel to Markdown コンバーター

**入力**: `/specs/001-excel-to-markdown/`の設計ドキュメント
**前提条件**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml

**TDD必須**: 憲法原則IIIにより、すべての機能をRed-Green-Refactorサイクルで実装

**組織化**: タスクはユーザーストーリー別にグループ化され、各ストーリーを独立して実装・テスト可能

## フォーマット: `[ID] [P?] [Story] 説明`

- **[P]**: 並列実行可能（異なるファイル、依存関係なし）
- **[Story]**: このタスクが属するユーザーストーリー（US1, US2, US3）
- 説明には正確なファイルパスを含める

---

## Phase 1: セットアップ（共有インフラストラクチャ）

**目的**: プロジェクト初期化と基本構造（Python + Svelte 両方）

- [ ] T001 プロジェクトルートディレクトリ構造を作成（src/xl2md/, tests/, frontend/, docs/）
- [ ] T002 Poetryで pyproject.toml を初期化（Python 3.11+、バージョン0.1.0、xl2md CLIエントリーポイント）
- [ ] T003 [P] Pythonバックエンド依存関係を pyproject.toml に追加（markitdown, pandas 2.0+, openpyxl 3.1+, flask 3.0+, flask-cors 4.0+, click 8.1+）
- [ ] T004 [P] 開発用依存関係を追加（pytest 7.4+, pytest-cov, black, flake8, mypy, tabulate）
- [ ] T005 [P] .gitignore を作成（\_\_pycache\_\_, .venv, *.pyc, .pytest_cache, node_modules, dist, uploads/, outputs/）
- [ ] T006 [P] Dockerfile を作成（python:3.11-slim、Poetry環境、Flaskポート5000公開、uploads/outputs ディレクトリ生成）
- [ ] T007 [P] docker-compose.yml を作成（xl2md: ポート5000、volumes: src/, tests/, uploads/, outputs/、環境変数: FLASK_ENV, MAX_FILE_SIZE）
- [ ] T008 [P] docker-compose.dev.yml を作成（ソースコードリアルタイムマウント、Flask --reload オプション）
- [ ] T009 [P] フロントエンドを Vite + Svelte + TypeScript テンプレートで初期化（frontend/ ディレクトリ）
- [ ] T010 [P] SMUIコンポーネントをインストール（frontend/ で npm install --save-dev @smui/button @smui/snackbar @smui/linear-progress @smui/card）
- [ ] T011 [P] frontend/vite.config.ts を設定（プロキシ: /api → http://localhost:5000、VITE_API_URL 環境変数）
- [ ] T012 [P] frontend/tsconfig.json を設定（strict: true、TypeScript 5.3+）

---

## Phase 2: 基盤（ブロッキング前提条件）

**目的**: すべてのユーザーストーリー実装前に完了必須のコアインフラストラクチャ

**⚠️ 重要**: このPhase完了までユーザーストーリー作業を開始不可

- [ ] T013 src/xl2md/\_\_init\_\_.py を作成（パッケージ初期化、バージョンインポート）
- [ ] T014 [P] src/xl2md/\_\_version\_\_.py を作成（\_\_version\_\_ = "0.1.0"）
- [ ] T015 [P] src/xl2md/core/\_\_init\_\_.py を作成
- [ ] T016 [P] src/xl2md/core/exceptions.py を作成（XL2MDError, FileNotFoundError, InvalidExcelFileError, FileSizeExceededError, ProtectedFileError, ConversionError の例外階層と日本語メッセージ）
- [ ] T017 [P] tests/\_\_init\_\_.py とサブディレクトリ（contract/, integration/, unit/, performance/）を作成
- [ ] T018 [P] tests/integration/fixtures/ ディレクトリを作成
- [ ] T019 [P] pytest.ini を作成（testpaths=tests、カバレッジ設定 --cov=src/xl2md、--verbose）
- [ ] T020 テスト用サンプルExcelファイルを作成 tests/integration/fixtures/simple.xlsx（単一シート、基本データ3列×10行）
- [ ] T021 [P] テスト用サンプルExcelファイルを作成 tests/integration/fixtures/multi_sheet.xlsx（3シート、各シートに異なるデータ）
- [ ] T022 [P] テスト用サンプルExcelファイルを作成 tests/integration/fixtures/with_whitespace.xlsx（過剰な空白行・空列を含む）
- [ ] T023 [P] テスト用サンプルExcelファイルを作成 tests/integration/fixtures/large.xlsx（10シート・1000行、SC-001パフォーマンステスト用）

**チェックポイント**: 基盤準備完了 - ユーザーストーリー実装を並列開始可能

---

## Phase 3: ユーザーストーリー1 - コマンドラインバッチ変換 (優先度: P1) 🎯 MVP

**ゴール**: ExcelファイルをCLIコマンドで変換し、適切にフォーマットされたMarkdownファイルを生成する。これだけで完全に動作するMVPを提供。

**独立テスト**: `xl2md convert input.xlsx output.md` を実行し、生成されたMarkdownに正しいテーブルが含まれることを検証

### US1テスト（TDD: Red）

> **重要**: これらのテストを最初に書き、実装前に失敗することを確認

- [ ] T024 [P] [US1] コントラクトテスト tests/contract/test_core_api.py を作成（ExcelToMarkdownConverter の公開APIテスト: convert_file(), convert_string()）
- [ ] T025 [P] [US1] コントラクトテスト tests/contract/test_cli_interface.py を作成（xl2md convert コマンドの引数、オプション、終了コードテスト）
- [ ] T026 [P] [US1] 統合テスト tests/integration/test_excel_to_markdown.py を作成（simple.xlsx, multi_sheet.xlsx を使ったエンドツーエンド変換テスト）
- [ ] T027 [P] [US1] ユニットテスト tests/unit/test_validator.py を作成（ファイル検証ロジック: 存在確認、サイズ、形式、保護）
- [ ] T028 [P] [US1] ユニットテスト tests/unit/test_converter.py を作成（変換パイプラインのユニットテスト）
- [ ] T029 [P] [US1] ユニットテスト tests/unit/test_cleaner.py を作成（WhitespaceCleaner の空白削除・正規化テスト）

### US1実装（TDD: Green）

- [ ] T030 [P] [US1] src/xl2md/core/validator.py を実装（FileValidator: ファイル存在確認、50MBサイズチェック、.xlsx形式検証、パスワード保護検出）
- [ ] T031 [P] [US1] src/xl2md/core/models.py を作成（data-model.md の定義に基づく: ExcelFile, Worksheet, Cell, CellDataType, MarkdownDocument, MarkdownSection, ConversionJob, ConversionPipeline, PipelineStage, ConversionStats dataclasses）
- [ ] T032 [US1] src/xl2md/core/converter.py を実装（ExcelToMarkdownConverter クラス、Markitdownで基本変換、複数シート対応）
- [ ] T033 [US1] src/xl2md/core/processor.py を実装（PandasProcessor クラス、DataFrame空白行・空列削除、tabulate でMarkdownテーブル生成）
- [ ] T034 [US1] src/xl2md/core/cleaner.py を実装（WhitespaceCleaner クラス、連続空行圧縮、末尾空白正規化、Markdown特殊文字エスケープ）
- [ ] T035 [US1] src/xl2md/core/converter.py にパイプラインロジックを統合（markitdown → pandas → cleaner の2段階フロー）
- [ ] T036 [US1] src/xl2md/core/ 全モジュールにPythonロギング設定を追加（getLogger(__name__)、日本語ログメッセージ、DEBUG/INFO/WARN/ERROR）
- [ ] T037 [US1] src/xl2md/cli/\_\_init\_\_.py を作成
- [ ] T038 [US1] src/xl2md/cli/main.py を実装（Click CLI: xl2md convert コマンド、オプション: --output/-o, --verbose/-v, --json, --no-clean-whitespace, --max-empty-rows）
- [ ] T039 [US1] pyproject.toml に CLIエントリーポイントを追加（[tool.poetry.scripts] xl2md = "xl2md.cli.main:cli"）
- [ ] T040 [US1] T024-T029 のテストが全てパス（Green）することを確認

### US1リファクタリング（TDD: Refactor）

- [ ] T041 [US1] コードレビュー: converter.py, processor.py, cleaner.py の重複コード削除・関数分割
- [ ] T042 [US1] 型ヒント（Type hints）を src/xl2md/core/ 全関数・クラスに追加

**チェックポイント**: US1完全に機能し独立してテスト可能。CLIでExcel→Markdown変換が動作。MVPとしてデプロイ可能。

---

## Phase 4: ユーザーストーリー2 - Webインターフェースのアップロードとダウンロード (優先度: P2)

**ゴール**: ブラウザからExcelファイルをアップロードし、変換されたMarkdownファイルをダウンロードできる。進捗インジケーター付きSvelte UIを提供。

**独立テスト**: `docker-compose up` でバックエンド起動 → `npm run dev` でフロントエンド起動 → http://localhost:5173 でファイルアップロード → Markdownファイルのダウンロードを確認

**依存関係**: US1のコア変換ロジック（converter.py, processor.py, cleaner.py）完了必須

### US2テスト（TDD: Red）

- [ ] T043 [P] [US2] コントラクトテスト tests/contract/test_web_api.py を作成（POST /api/convert のリクエスト/レスポンス形式、エラーコード、ヘッダー確認。contracts/api.yaml 準拠）
- [ ] T044 [P] [US2] 統合テスト tests/integration/test_web_api.py を作成（Flaskテストクライアントで実際のファイルアップロード・ダウンロード・エラーハンドリングテスト）

### US2実装（Flaskバックエンド: TDD: Green）

- [ ] T045 [P] [US2] src/xl2md/web/\_\_init\_\_.py を作成
- [ ] T046 [P] [US2] src/xl2md/web/config.py を実装（Config基底クラス、DevelopmentConfig、ProductionConfig: MAX_CONTENT_LENGTH=50MB, UPLOAD_FOLDER, CORS設定）
- [ ] T047 [P] [US2] src/xl2md/web/errors.py を実装（APIError例外階層、@app.errorhandler で JSON形式エラーレスポンス返却、エラーコード: NO_FILE_SELECTED, EMPTY_FILENAME, INVALID_FORMAT, FILE_TOO_LARGE, PROTECTED_FILE, CONVERSION_ERROR, INTERNAL_ERROR）
- [ ] T048 [P] [US2] src/xl2md/web/api/\_\_init\_\_.py を作成（Flask Blueprint "api" 定義）
- [ ] T049 [US2] src/xl2md/web/api/routes.py を実装（POST /api/convert: ファイルバリデーション → 変換 → Markdownダウンロード返却、GET /health: ステータスJSON返却。contracts/api.yaml 完全準拠）
- [ ] T050 [US2] src/xl2md/web/app.py を実装（create_app() ファクトリ: Config適用、flask-cors設定（開発: localhost:5173許可）、Blueprintを/apiプレフィックスで登録）
- [ ] T051 [US2] src/xl2md/cli/main.py に xl2md web サブコマンドを追加（Flask起動、--host, --port オプション）

### US2実装（Svelteフロントエンド: TDD: Green）

- [ ] T052 [P] [US2] frontend/src/lib/types.ts を作成（ErrorCode, APIError, HealthCheckResponse, UploadState 型定義。data-model.md のTypeScript型定義参照）
- [ ] T053 [P] [US2] frontend/src/lib/api.ts を実装（convertExcel(): XHR使用、アップロード進捗コールバック対応、Blob返却。downloadBlob(): a要素クリックでファイルダウンロード）
- [ ] T054 [P] [US2] frontend/src/components/FileUpload.svelte を実装（@smui/button、HTML5ドラッグ&ドロップ、クリックでファイル選択、.xlsxのみ受付、選択ファイル名表示）
- [ ] T055 [P] [US2] frontend/src/components/ProgressBar.svelte を実装（@smui/linear-progress、アップロード進捗0-100%表示、変換中インジケーター）
- [ ] T056 [P] [US2] frontend/src/components/Notification.svelte を実装（@smui/snackbar、成功メッセージ・エラーメッセージ表示、日本語メッセージ）
- [ ] T057 [US2] frontend/src/App.svelte を実装（UploadState管理: idle → uploading → converting → completed/error、FileUpload/ProgressBar/Notification コンポーネント統合、api.ts経由でバックエンド呼び出し）
- [ ] T058 [US2] T043-T044のテストが全てパス（Green）することを確認

### US2リファクタリング（TDD: Refactor）

- [ ] T059 [US2] src/xl2md/web/api/routes.py のファイルアップロードロジックをヘルパー関数に分割（バリデーション・変換・クリーンアップを分離）
- [ ] T060 [US2] frontend/ のコンポーネントに TypeScript strict モード準拠の型アノテーションを追加・確認

**チェックポイント**: US2完全に機能し独立してテスト可能。非技術系ユーザーがブラウザ経由で変換可能。

---

## Phase 5: ユーザーストーリー3 - 空白のクリーンアップとフォーマット (優先度: P3)

**ゴール**: 過剰な空白行・空列・結合セル・空白セルを高度に処理し、プロフェッショナルなMarkdown出力を生成する

**独立テスト**: クリーンアップ有効/無効で同じExcelファイルを変換し、出力ファイルサイズと可読性を比較して改善を検証

**依存関係**: US1のcleaner.py/processor.py 基本機能を拡張

### US3テスト（TDD: Red）

- [ ] T061 [P] [US3] ユニットテスト tests/unit/test_cleaner_advanced.py を作成（結合セル処理、空白セル左詰め、連続空行2行以上→1行圧縮、Markdown特殊文字エスケープの詳細テスト）
- [ ] T062 [P] [US3] 統合テスト tests/integration/test_whitespace_cleanup.py を作成（クリーンアップ前後のファイルサイズ比較、FR-005/FR-006/FR-007/FR-022/FR-023 検証）
- [ ] T063 [P] [US3] tests/integration/fixtures/merged_cells.xlsx を作成（結合セルを含むExcelファイル）
- [ ] T064 [P] [US3] tests/integration/fixtures/blank_cells.xlsx を作成（空白セルを含むExcelファイル）

### US3実装（TDD: Green）

- [ ] T065 [US3] src/xl2md/core/cleaner.py に結合セル処理ロジックを追加（FR-022: openpyxlの merged_cells を検出し、値のあるセルのみ保持、他は空白）
- [ ] T066 [US3] src/xl2md/core/processor.py に空白セル左詰めロジックを追加（FR-023: 各行でdropnaして左詰め、pandasのapplyで処理）
- [ ] T067 [US3] src/xl2md/core/cleaner.py に連続空行削除の閾値処理を追加（FR-005: 2行以上の連続空行を1行に圧縮、max_empty_rows パラメータ対応）
- [ ] T068 [US3] src/xl2md/core/converter.py のパイプラインに高度なクリーンアップオプションを統合（FR-006: 末尾空列削除、FR-007: 複数スペース正規化）
- [ ] T069 [US3] src/xl2md/cli/main.py に --aggressive-cleanup オプションを追加（デフォルト無効、有効時に高度なクリーンアップ実行）
- [ ] T070 [US3] T061-T062のテストが全てパス（Green）することを確認

### US3リファクタリング（TDD: Refactor）

- [ ] T071 [US3] src/xl2md/core/cleaner.py と src/xl2md/core/processor.py のクリーンアップロジックを整理（重複排除、処理の責務を明確化）
- [ ] T072 [US3] ConversionStats にクリーンアップ統計を追加（empty_rows_removed, empty_cols_removed, merged_cells_processed を src/xl2md/core/models.py で更新）

**チェックポイント**: US3完全に機能。すべてのユーザーストーリーが独立してテスト可能かつ動作。

---

## Phase 6: 最終調整とクロスカッティング

**目的**: ドキュメント、パフォーマンス、プロダクション準備

- [ ] T073 [P] パフォーマンステスト tests/performance/test_large_files.py を作成（large.xlsx: 10シート・1000行を5秒以内に変換、50MB近いファイル処理）
- [ ] T074 パフォーマンステストを実行し、成功基準 SC-001（5秒以内）、SC-005（50MB処理）を検証
- [ ] T075 [P] frontend/tests/FileUpload.test.ts を作成（Vitest + Svelte Testing Library でコンポーネントテスト）
- [ ] T076 [P] frontend/ で npm run build を実行し dist/ ビルド成果物が正常に生成されることを確認
- [ ] T077 [P] README.md を完成（Docker起動手順、CLI使用例、フロントエンド開発方法、日本語）
- [ ] T078 [P] docs/api.md を作成（ExcelToMarkdownConverter, PandasProcessor, WhitespaceCleaner APIリファレンス、日本語）
- [ ] T079 [P] docs/cli.md を作成（全CLIオプション説明、使用例、日本語）
- [ ] T080 [P] .github/workflows/ci.yml を作成（GitHub Actions: pytest --cov, black, flake8, mypy, npm run build）
- [ ] T081 全テスト実行（pytest --cov=src/xl2md --cov-report=html）し、カバレッジ > 80% を確認
- [ ] T082 [P] コード品質チェック（black src/ tests/、flake8 src/ tests/、mypy src/）を実行
- [ ] T083 docker-compose up --build でDockerビルドとFlask APIの動作を確認（GET /health → {"status": "ok"} レスポンス確認）
- [ ] T084 [P] CHANGELOG.md を完成（バージョン0.1.0セクション: 全機能を記録）

---

## 依存関係グラフ

```
Phase 1 (Setup: T001-T012)
    ↓
Phase 2 (Foundational: T013-T023) ← 全てのUSの前提条件
    ↓
    ├─→ Phase 3 (US1: CLI T024-T042) 🎯 MVP ← 独立
    │       ↓ （コア変換ロジック完了後）
    │   Phase 4 (US2: Web T043-T060) ← US1のcore/完了必須
    │       ↓
    │   Phase 5 (US3: Cleanup T061-T072) ← US1のcleaner.py/processor.py 拡張
    ↓
Phase 6 (Polish: T073-T084) ← 全US完了後
```

### ストーリー完了順序

1. **Phase 1 & 2**: セットアップと基盤（T001-T023）
2. **Phase 3 (US1)**: CLIバッチ変換（T024-T042）- **MVPデプロイ可能ポイント**
3. **Phase 4 (US2)**: Webインターフェース（T043-T060）
4. **Phase 5 (US3)**: 高度なクリーンアップ（T061-T072）
5. **Phase 6**: 最終調整（T073-T084）

---

## 並列実行の機会

### Phase 1: セットアップ
- T003, T004, T005 を並列実行可能（依存関係なし）
- T006, T007, T008 を並列実行可能（Dockerfile, docker-compose, frontend）
- T009, T010, T011, T012 を並列実行可能

### Phase 2: 基盤
- T014, T015, T016, T017, T018, T019 を並列実行可能
- T020, T021, T022, T023 を並列実行可能（fixturesファイル作成）

### Phase 3: US1
**テスト（Red）**:
- T024, T025, T026, T027, T028, T029 を並列実行可能

**実装（Green）**:
- T030, T031 を並列実行可能（validator, models）
- T032, T033, T034 は T031 完了後に並列実行可能（converter, processor, cleaner）
- T037, T038 は T035 完了後に実行

### Phase 4: US2
**テスト（Red）**:
- T043, T044 を並列実行可能

**Flaskバックエンド実装（Green）**:
- T045, T046, T047, T048 を並列実行可能（各ファイル独立）

**Svelteフロントエンド実装（Green）**:
- T052, T053, T054, T055, T056 を並列実行可能（型定義・APIクライアント・各コンポーネント）

### Phase 5: US3
**テスト（Red）**:
- T061, T062, T063, T064 を並列実行可能

### Phase 6: 最終調整
- T073, T075, T077, T078, T079, T080 を並列実行可能
- T082, T084 を並列実行可能

---

## 実装戦略

### MVP優先（推奨）

**MVP = Phase 1 + Phase 2 + Phase 3（US1のみ）**

最小限の実装で価値を提供:
1. T001-T023: プロジェクト基盤
2. T024-T042: CLIバッチ変換（コア機能）

この時点で:
- ✅ CLIでExcel→Markdown変換が動作（`xl2md convert`）
- ✅ 空白クリーンアップ基本機能
- ✅ Dockerで実行可能
- ✅ 完全にテスト済み
- ✅ デプロイ可能

### 段階的デリバリー

1. Setup + Foundational → 基盤準備完了
2. Phase 3 (US1) 完了 → **MVPデプロイ** (`xl2md convert`)
3. Phase 4 (US2) 完了 → Webインターフェース追加（Flask + Svelte）
4. Phase 5 (US3) 完了 → 高度なクリーンアップ機能追加
5. Phase 6 完了 → プロダクション品質

### バージョニング
- **v0.1.0-alpha**: Phase 3完了（CLI MVP）
- **v0.2.0**: Phase 4完了（Webインターフェース）
- **v0.3.0**: Phase 5完了（高度なクリーンアップ）
- **v1.0.0**: Phase 6完了（プロダクション準備）

---

## タスク統計

- **総タスク数**: 84
- **Phase 1 (セットアップ)**: 12タスク（T001-T012）
- **Phase 2 (基盤)**: 11タスク（T013-T023）
- **Phase 3 (US1 - MVP)**: 19タスク（T024-T042）
- **Phase 4 (US2 - Web)**: 18タスク（T043-T060）
- **Phase 5 (US3 - Cleanup)**: 12タスク（T061-T072）
- **Phase 6 (最終調整)**: 12タスク（T073-T084）

### ユーザーストーリー別タスク数

- **US1 (CLI)**: 19タスク（T024-T042）
- **US2 (Web: Flask + Svelte)**: 18タスク（T043-T060）
- **US3 (Cleanup)**: 12タスク（T061-T072）

### 並列実行可能タスク数

- **Phase 1**: 10 / 12タスク
- **Phase 2**: 10 / 11タスク
- **Phase 3**: 8 / 19タスク
- **Phase 4**: 9 / 18タスク
- **Phase 5**: 4 / 12タスク
- **Phase 6**: 7 / 12タスク

**合計**: 約48タスク（57%）が並列実行可能

---

## フォーマット検証

✅ 全タスクがチェックリスト形式（`- [ ] [ID] [P?] [Story?] 説明`）に準拠
✅ 全タスクに明確なファイルパスを含む
✅ ユーザーストーリーラベル（[US1], [US2], [US3]）が適切に付与
✅ 並列実行可能タスクに[P]マーカーが付与
✅ TDD順序（Red→Green→Refactor）に従う
✅ Svelte + TypeScript フロントエンドタスクが追加（plan.md更新に対応）
✅ Flask Blueprint 構造（src/xl2md/web/api/routes.py）に対応
✅ Docker + docker-compose タスクが追加

---

**更新日**: 2026-02-20
**ブランチ**: `001-excel-to-markdown`
**主な変更点**:
- US2（Phase 4）: Jinja2テンプレートからSvelte + TypeScript + SMUIフロントエンドに刷新
- Flask API: Blueprint構造（src/xl2md/web/api/routes.py）に対応
- src/xl2md/web/config.py と src/xl2md/web/errors.py を追加
- Docker + docker-compose セットアップタスクを追加
- frontend/ ディレクトリ初期化・SMUI設定タスクを追加
- TypeScript型定義（frontend/src/lib/types.ts）とAPIクライアント（frontend/src/lib/api.ts）タスクを追加
**次のステップ**: `/speckit.implement` コマンドでタスク実行を開始
