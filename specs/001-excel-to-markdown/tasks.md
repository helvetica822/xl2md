# Tasks: Excel to Markdown コンバーター

**入力**: `/specs/001-excel-to-markdown/`の設計ドキュメント
**前提条件**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml

**TDD必須**: 憲法原則IIIにより、すべての機能をRed-Green-Refactorサイクルで実装

**組織化**: タスクはユーザーストーリー別にグループ化され、各ストーリーを独立して実装・テスト可能

## フォーマット: `[ID] [P?] [Story] 説明`

- **[P]**: 並列実行可能（異なるファイル、依存関係なし）
- **[Story]**: このタスクが属するユーザーストーリー（US1, US2, US3）
- 説明には正確なファイルパスを含める

## Phase 1: セットアップ（共有インフラストラクチャ）

**目的**: プロジェクト初期化と基本構造

- [ ] T001 プロジェクトルートディレクトリ構造を作成（src/, tests/, docs/）
- [ ] T002 Poetryでpyproject.tomlを初期化（Python 3.11+、バージョン0.1.0）
- [ ] T003 [P] 主要依存関係をpyproject.tomlに追加（markitdown, pandas, openpyxl, flask, click, pytest）
- [ ] T004 [P] 開発用依存関係を追加（black, flake8, mypy, pytest-cov）
- [ ] T005 [P] .gitignoreファイルを作成（__pycache__, .venv, *.pyc, .pytest_cache）
- [ ] T006 [P] README.mdに日本語でプロジェクト概要を記述
- [ ] T007 [P] CHANGELOG.mdを作成（バージョン0.1.0セクション）

---

## Phase 2: 基盤（ブロッキング前提条件）

**目的**: すべてのユーザーストーリー実装前に完了必須のコアインフラストラクチャ

**⚠️ 重要**: このPhase完了までユーザーストーリー作業を開始不可

- [ ] T008 src/xl2md/__init__.py を作成（パッケージ初期化、バージョン定義）
- [ ] T009 [P] src/xl2md/core/__init__.py を作成
- [ ] T010 [P] src/xl2md/core/exceptions.py を作成（XL2MDError, FileNotFoundError, InvalidExcelFileError, FileSizeExceededError, ProtectedFileError, ConversionError）
- [ ] T011 [P] tests/__init__.py とサブディレクトリ（contract/, integration/, unit/, performance/）を作成
- [ ] T012 [P] tests/integration/fixtures/ ディレクトリを作成（テスト用Excelファイル配置用）
- [ ] T013 [P] pytest.iniを作成（テストパス、カバレッジ設定、日本語出力）
- [ ] T014 テスト用サンプルExcelファイルを作成 tests/integration/fixtures/simple.xlsx（単一シート、基本データ）
- [ ] T015 [P] テスト用サンプルExcelファイルを作成 tests/integration/fixtures/multi_sheet.xlsx（複数シート）
- [ ] T016 [P] テスト用サンプルExcelファイルを作成 tests/integration/fixtures/with_whitespace.xlsx（過剰な空白を含む）

**チェックポイント**: 基盤準備完了 - ユーザーストーリー実装を並列開始可能

---

## Phase 3: ユーザーストーリー1 - コマンドラインバッチ変換 (優先度: P1) 🎯 MVP

**ゴール**: ExcelファイルをCLIコマンドで入力し、Markdown出力を生成する。これだけで完全に動作するMVPを提供。

**独立テスト**: `xl2md convert input.xlsx output.md`を実行し、生成されたMarkdownファイルが正しいテーブルを含むことを検証

### US1テスト（TDD: Red）

> **重要**: これらのテストを最初に書き、実装前に失敗することを確認

- [ ] T017 [P] [US1] コントラクトテスト tests/contract/test_core_api.py を作成（ExcelToMarkdownConverter APIのテスト）
- [ ] T018 [P] [US1] コントラクトテスト tests/contract/test_cli_interface.py を作成（xl2md convertコマンドのテスト）
- [ ] T019 [P] [US1] 統合テスト tests/integration/test_excel_to_markdown.py を作成（エンドツーエンド変換テスト）
- [ ] T020 [P] [US1] ユニットテスト tests/unit/test_validator.py を作成（ファイル検証ロジックテスト）

### US1実装（TDD: Green）

- [ ] T021 [P] [US1] src/xl2md/core/validator.py を実装（ファイル存在確認、サイズチェック、形式検証、保護ファイル検出）
- [ ] T022 [P] [US1] data-model.mdの定義に基づいて src/xl2md/core/models.py を作成（ExcelFile, Worksheet, Cell, MarkdownDocument, ConversionJob, ConversionPipeline dataclasses）
- [ ] T023 [US1] src/xl2md/core/converter.py を実装（ExcelToMarkdownConverter クラス、Markitdown統合）
- [ ] T024 [US1] src/xl2md/core/processor.py を実装（PandasProcessor クラス、DataFrame加工ロジック）
- [ ] T025 [US1] src/xl2md/core/cleaner.py を実装（WhitespaceCleaner クラス、空白削除、正規化）
- [ ] T026 [US1] converter.py, processor.py, cleaner.py を統合したパイプラインロジックを実装
- [ ] T027 [US1] 日本語エラーメッセージをexceptions.pyに追加（各例外にコンテキストとヒント）
- [ ] T028 [US1] Pythonロギング設定を追加（setup_logging関数、日本語ログメッセージ、DEBUGレベル）
- [ ] T029 [US1] src/xl2md/cli/__init__.py を作成
- [ ] T030 [US1] src/xl2md/cli/main.py を実装（Click使用、xl2md convertコマンド、オプション: --output, --verbose, --json, --no-clean-whitespace, --max-empty-rows）
- [ ] T031 [US1] pyproject.tomlに CLIエントリーポイント [tool.poetry.scripts] xl2md を追加
- [ ] T032 [US1] T017-T020のテストが全てパス（Green）することを確認

### US1リファクタリング（TDD: Refactor）

- [ ] T033 [US1] コードレビュー: converter.py, processor.py, cleaner.pyの重複コード削除
- [ ] T034 [US1] docstringを日本語で全関数・クラスに追加
- [ ] T035 [US1] 型ヒント（Type hints）を全関数に追加

**チェックポイント**: US1完全に機能し独立してテスト可能。MVPとしてデプロイ可能。

---

## Phase 4: ユーザーストーリー2 - Webインターフェースのアップロードとダウンロード (優先度: P2)

**ゴール**: 非技術系ユーザーがブラウザからExcelファイルをアップロードし、Markdownをダウンロードできる

**独立テスト**: WebブラウザでアップロードフォームからExcelをアップロードし、Markdownファイルがダウンロードされることを検証

**依存関係**: US1のコア変換ロジック完了必須

### US2テスト（TDD: Red）

- [ ] T036 [P] [US2] 統合テスト tests/integration/test_web_upload.py を作成（Flaskアプリのテスト、ファイルアップロード、ダウンロード）
- [ ] T037 [P] [US2] ユニットテスト tests/unit/test_web_routes.py を作成（ルートハンドラーのテスト）

### US2実装（TDD: Green）

- [ ] T038 [P] [US2] src/xl2md/web/__init__.py を作成
- [ ] T039 [US2] src/xl2md/web/app.py を実装（Flask app初期化、設定: MAX_CONTENT_LENGTH=50MB、UPLOAD_FOLDER）
- [ ] T040 [US2] src/xl2md/web/routes.py を実装（GET /, POST /upload, GET /health エンドポイント、contracts/api.yamlに従う）
- [ ] T041 [US2] 一時ファイル管理ロジックを routes.py に追加（tempfile使用、アップロード後クリーンアップ）
- [ ] T042 [P] [US2] src/xl2md/web/templates/index.html を作成（アップロードフォーム、日本語UI）
- [ ] T043 [P] [US2] src/xl2md/web/templates/upload.html を作成（アップロード中の進捗表示、エラー表示）
- [ ] T044 [P] [US2] src/xl2md/web/static/style.css を作成（最小限のスタイル）
- [ ] T045 [US2] エラーハンドリングを routes.py に追加（400, 413, 500エラー、日本語エラーメッセージ）
- [ ] T046 [US2] xl2md webコマンドをcli/main.pyに追加（Flaskアプリ起動、--host, --port オプション）
- [ ] T047 [US2] T036-T037のテストが全てパス（Green）することを確認

### US2リファクタリング（TDD: Refactor）

- [ ] T048 [US2] routes.pyのファイルアップロードロジックを関数化（再利用性向上）
- [ ] T049 [US2] HTMLテンプレートのレイアウト共通化（base.htmlテンプレート継承）

**チェックポイント**: US2完全に機能し独立してテスト可能。非技術系ユーザーがWeb経由で変換可能。

---

## Phase 5: ユーザーストーリー3 - 空白のクリーンアップとフォーマット (優先度: P3)

**ゴール**: 過剰な空白、結合セル、空白セルの高度な処理で、プロフェッショナルなMarkdown出力を生成

**独立テスト**: クリーンアップ有効/無効で同じExcelファイルを変換し、出力を比較して空白削減を検証

**依存関係**: US1のクリーンアップ基本機能を拡張

### US3テスト（TDD: Red）

- [ ] T050 [P] [US3] ユニットテスト tests/unit/test_cleaner_advanced.py を作成（結合セル処理、空白セル詰め、連続空行削除の高度なテスト）
- [ ] T051 [P] [US3] 統合テスト tests/integration/test_whitespace_cleanup.py を作成（クリーンアップ前後の比較テスト）
- [ ] T052 [P] [US3] テスト用サンプル tests/integration/fixtures/merged_cells.xlsx を作成（結合セルを含む）
- [ ] T053 [P] [US3] テスト用サンプル tests/integration/fixtures/blank_cells.xlsx を作成（空白セルを含む）

### US3実装（TDD: Green）

- [ ] T054 [US3] cleaner.py に結合セル処理ロジックを追加（FR-022: 値のあるセルのみ保持）
- [ ] T055 [US3] processor.py に空白セル詰めロジックを追加（FR-023: 左詰め処理、pandasのdropna活用）
- [ ] T056 [US3] cleaner.py に連続空行削除の閾値処理を追加（FR-005: 2行以上→1行に圧縮）
- [ ] T057 [US3] converter.py のパイプラインに高度なクリーンアップオプションを統合
- [ ] T058 [US3] CLIに --aggressive-cleanup オプションを追加（デフォルトはbasic、advancedで高度なクリーンアップ）
- [ ] T059 [US3] T050-T051のテストが全てパス（Green）することを確認

### US3リファクタリング（TDD: Refactor）

- [ ] T060 [US3] cleaner.py とprocessor.py のクリーンアップロジックを整理（重複排除、関数分割）
- [ ] T061 [US3] クリーンアップ統計情報（削除した空行数、空列数）をConversionStats に追加

**チェックポイント**: US3完全に機能。すべてのユーザーストーリーが独立してテスト可能かつ動作。

---

## Phase 6: 最終調整とクロスカッティング

**目的**: ドキュメント、パフォーマンス、プロダクション準備

- [ ] T062 [P] README.mdを完成（インストール手順、使用例、コントリビューション）
- [ ] T063 [P] docs/api.md を作成（コアライブラリAPI文書、日本語）
- [ ] T064 [P] docs/cli.md を作成（CLI使用方法、全オプション説明、日本語）
- [ ] T065 [P] docs/web.md を作成（Webインターフェース使用方法、日本語）
- [ ] T066 [P] パフォーマンステスト tests/performance/test_large_files.py を作成（50MB近いファイル、1000行Excelファイル）
- [ ] T067 パフォーマンステストを実行し、成功基準SC-001（5秒以内）、SC-005（50MB処理）を検証
- [ ] T068 [P] CHANGELOG.mdに全機能を記録（バージョン0.1.0セクション完成）
- [ ] T069 [P] .github/workflows/ci.yml を作成（GitHub Actions: pytest, black, flake8）
- [ ] T070 全テスト実行（pytest --cov=src/xl2md --cov-report=html）し、カバレッジ>80%を確認
- [ ] T071 [P] コード品質チェック（black, flake8, mypy）を全ファイルに実行
- [ ] T072 憲法チェック最終確認（8原則すべてに準拠確認）
- [ ] T073 poetry build でパッケージビルドし、インストールテスト

---

## 依存関係グラフ

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← 全てのUSの前提条件
    ↓
    ├─→ Phase 3 (US1: CLI) 🎯 MVP ← 独立
    │       ↓
    │   Phase 4 (US2: Web) ← US1のコア変換ロジックに依存
    │       ↓
    │   Phase 5 (US3: Cleanup) ← US1のクリーンアップ基本機能を拡張
    ↓
Phase 6 (Polish) ← 全US完了後
```

### ストーリー完了順序

1. **Phase 1 & 2**: セットアップと基盤（T001-T016）
2. **Phase 3 (US1)**: CLIバッチ変換（T017-T035）- **MVPデプロイ可能ポイント**
3. **Phase 4 (US2)**: Webインターフェース（T036-T049）
4. **Phase 5 (US3)**: 高度なクリーンアップ（T050-T061）
5. **Phase 6**: 最終調整（T062-T073）

---

## 並列実行の機会

### Phase 1: セットアップ
- T003, T004, T005, T006, T007 を並列実行可能（異なるファイル）

### Phase 2: 基盤
- T009, T010, T011, T012, T013 を並列実行可能
- T014, T015, T016 を並列実行可能（fixturesファイル作成）

### Phase 3: US1
**テスト（Red）**:
- T017, T018, T019, T020 を並列実行可能

**実装（Green）**:
- T021, T022 を並列実行可能（validator, models）
- T023, T024, T025 は T022完了後に並列実行可能（converter, processor, cleaner）
- T029, T030 は T026完了後に実行

### Phase 4: US2
**テスト（Red）**:
- T036, T037 を並列実行可能

**実装（Green）**:
- T042, T043, T044 を並列実行可能（HTML/CSS）

### Phase 5: US3
**テスト（Red）**:
- T050, T051, T052, T053 を並列実行可能

### Phase 6: 最終調整
- T062, T063, T064, T065 を並列実行可能（ドキュメント）
- T066, T068, T069, T071 を並列実行可能

---

## 実装戦略

### MVP優先（推奨）

**MVP = Phase 1 + Phase 2 + Phase 3（US1のみ）**

最小限の実装で価値を提供:
1. T001-T016: プロジェクト基盤
2. T017-T035: CLIバッチ変換（コア機能）

この時点で:
- ✅ CLIでExcel→Markdown変換が動作
- ✅ 空白クリーンアップ基本機能
- ✅ 完全にテスト済み
- ✅ デプロイ可能

### 段階的デリバリー

**MVP後の拡張**:
- **v0.2.0**: Phase 4（US2: Webインターフェース）追加
- **v0.3.0**: Phase 5（US3: 高度なクリーンアップ）追加
- **v1.0.0**: Phase 6完了、プロダクション準備

---

## タスク統計

- **総タスク数**: 73
- **Phase 1 (セットアップ)**: 7タスク
- **Phase 2 (基盤)**: 9タスク
- **Phase 3 (US1 - MVP)**: 19タスク
- **Phase 4 (US2)**: 14タスク
- **Phase 5 (US3)**: 12タスク
- **Phase 6 (最終調整)**: 12タスク

### ユーザーストーリー別タスク数

- **US1 (CLI)**: 19タスク（T017-T035）
- **US2 (Web)**: 14タスク（T036-T049）
- **US3 (Cleanup)**: 12タスク（T050-T061）

### 並列実行可能タスク数

- **Phase 1**: 5 / 7タスク
- **Phase 2**: 9 / 9タスク
- **Phase 3**: 7 / 19タスク
- **Phase 4**: 6 / 14タスク
- **Phase 5**: 4 / 12タスク
- **Phase 6**: 8 / 12タスク

**合計**: 39タスク（53%）が並列実行可能

---

## フォーマット検証

✅ 全タスクがチェックリスト形式（`- [ ] [ID] [P?] [Story?] 説明`）に準拠
✅ 全タスクに明確なファイルパスを含む
✅ ユーザーストーリーラベル（[US1], [US2], [US3]）が適切に付与
✅ 並列実行可能タスクに[P]マーカーが付与
✅ TDD順序（Red→Green→Refactor）に従う

---

**生成日**: 2026-02-17
**ブランチ**: `001-excel-to-markdown`
**次のステップ**: `/speckit.implement`コマンドでタスク実行を開始
