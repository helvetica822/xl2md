# 実装計画: Excel to Markdown コンバーター

**ブランチ**: `001-excel-to-markdown` | **日付**: 2026-02-17 | **仕様**: [spec.md](./spec.md)
**入力**: `/specs/001-excel-to-markdown/spec.md`の機能仕様

## 概要

ExcelファイルをMarkdown形式に変換するアプリケーション。コマンドラインインターフェースとWebインターフェースの両方を提供し、過剰な空白を自動的にクリーンアップして、読みやすいMarkdownドキュメントを生成する。

**技術アプローチ**:
- コアロジックをライブラリとして実装（憲法原則I）
- **変換パイプライン**:
  1. MakitdownライブラリでExcel→Markdown基本変換
  2. pandasでMarkdown中間データを加工・整形
  3. 最終的なMarkdown出力を生成
- CLIを主要インターフェースとして実装（憲法原則II）
- FlaskでWebインターフェースを提供（二次的なインターフェース）
- Poetryで依存関係とプロジェクト管理

## 技術コンテキスト

**言語/バージョン**: Python 3.11以降
**主要依存関係**:
- `makitdown` - Excel→Markdown基本変換
- `pandas` - データ加工・整形（Markdown後処理）
- `openpyxl` - Excelファイル読み取り（.xlsx形式、pandasのバックエンド）
- `flask` - Webインターフェース
- `click` - CLIフレームワーク

**ストレージ**: ファイルシステム（一時ファイルとアップロード処理用）
**テスト**: pytest（ユニット、統合、コントラクトテスト）
**ターゲットプラットフォーム**: Linux/macOS/Windows（クロスプラットフォーム）
**プロジェクトタイプ**: Web + CLI（ハイブリッド）
**パフォーマンス目標**:
- 1000行のExcelファイルを5秒以内に変換
- 最大50MBのファイルサイズをサポート
- メモリ使用量は処理ファイルサイズの3倍以下

**制約条件**:
- 50MB以上のファイルはエラー
- 保護されたExcelファイルはサポート外
- ブラウザ内プレビューは範囲外（ダウンロードのみ）

**規模/スコープ**:
- 単一ユーザー向けツール（認証不要）
- 3つの主要コンポーネント（ライブラリ、CLI、Webインターフェース）
- 約20の機能要件

## 憲法チェック

*ゲート: Phase 0リサーチ前に合格必須。Phase 1設計後に再チェック。*

### ✅ I. ライブラリファースト設計
- **準拠**: コア変換ロジックを`xl2md.core`ライブラリとして実装
- **検証**: ライブラリはCLIやFlaskに依存せず独立してテスト可能

### ✅ II. CLI as Primary Interface
- **準拠**: `xl2md` CLIコマンドを主要インターフェースとして実装
- **検証**: stdin/stdout/stderrプロトコル、JSON出力オプション、適切な終了コード

### ✅ III. テスト駆動開発（必須）
- **準拠**: すべての機能をRed-Green-Refactorサイクルで実装
- **検証**: テストを実装前に書き、ユーザー承認を得る

### ✅ IV. 統合テストによるコントラクト検証
- **準拠**: Excel読み取り、Markdown書き込み、ファイルI/Oの統合テスト必須
- **検証**: `tests/integration/`にエンドツーエンドテストを配置

### ✅ V. 日本語による開発コミュニケーション
- **準拠**: すべてのコメント、ドキュメント、エラーメッセージを日本語で記述
- **検証**: README.md、docstrings、ログメッセージが日本語

### ✅ VI. テキストによる観測可能性
- **準拠**: 構造化ログ、進捗表示、詳細モードを実装
- **検証**: Python `logging`モジュールで日本語ログメッセージ

### ✅ VII. セマンティックバージョニング
- **準拠**: 0.1.0から開始、MAJOR.MINOR.PATCH形式に従う
- **検証**: `pyproject.toml`でバージョン管理

### ✅ VIII. シンプルさとYAGNI原則
- **準拠**: 必要最小限の実装から開始、早期抽象化を避ける
- **検証**: 複雑さ追跡セクションで正当化されない限り、シンプルな実装を維持

### Phase 1後の再評価

**更新日**: 2026-02-17
**ステータス**: ✅ すべての憲法原則に準拠

- ✅ **I. ライブラリファースト**: `src/xl2md/core/`に独立したライブラリを実装予定
- ✅ **II. CLI as Primary**: `xl2md`コマンドをCLIコントラクトで定義済み
- ✅ **III. TDD必須**: Phase 2のタスク生成でRed-Green-Refactorサイクルを組み込む
- ✅ **IV. 統合テスト**: `tests/integration/`にエンドツーエンドテストを配置予定
- ✅ **V. 日本語コミュニケーション**: すべてのドキュメント、エラーメッセージを日本語で記述
- ✅ **VI. 観測可能性**: ログ、進捗表示、詳細モードを設計に組み込み済み
- ✅ **VII. バージョニング**: 0.1.0から開始、`pyproject.toml`で管理
- ✅ **VIII. シンプルさ**: 必要最小限の実装、複雑さ追跡セクションは空（違反なし）

**結論**: すべての憲法原則に準拠。Phase 2（タスク生成）に進む準備完了。

## プロジェクト構造

### ドキュメント（この機能）

```text
specs/001-excel-to-markdown/
├── spec.md              # 機能仕様（完了）
├── plan.md              # このファイル
├── research.md          # Phase 0出力
├── data-model.md        # Phase 1出力
├── quickstart.md        # Phase 1出力
├── contracts/           # Phase 1出力（OpenAPI仕様）
│   └── api.yaml
└── tasks.md             # Phase 2出力（/speckit.tasksコマンド）
```

### ソースコード（リポジトリルート）

```text
xl2md/                   # プロジェクトルート
├── pyproject.toml       # Poetry設定、依存関係、メタデータ
├── README.md            # 日本語プロジェクトドキュメント
├── CHANGELOG.md         # バージョン履歴
│
├── src/
│   └── xl2md/           # メインパッケージ
│       ├── __init__.py
│       ├── core/        # コア変換ライブラリ（憲法原則I）
│       │   ├── __init__.py
│       │   ├── converter.py      # Excel→Markdown変換ロジック
│       │   ├── processor.py      # pandas加工ロジック（後処理）
│       │   ├── cleaner.py        # 空白クリーンアップロジック
│       │   ├── validator.py      # ファイル検証ロジック
│       │   └── exceptions.py     # カスタム例外
│       │
│       ├── cli/         # CLIインターフェース（憲法原則II）
│       │   ├── __init__.py
│       │   └── main.py           # Clickベースのコマンド
│       │
│       └── web/         # Webインターフェース（Flask）
│           ├── __init__.py
│           ├── app.py            # Flask アプリケーション
│           ├── routes.py         # エンドポイント定義
│           ├── static/           # CSS、JS（最小限）
│           └── templates/        # Jinjaテンプレート
│               ├── index.html
│               └── upload.html
│
├── tests/               # テストスイート（憲法原則III、IV）
│   ├── __init__.py
│   ├── contract/        # ライブラリAPIとCLIコントラクトテスト
│   │   ├── test_core_api.py
│   │   └── test_cli_interface.py
│   ├── integration/     # エンドツーエンド変換テスト
│   │   ├── test_excel_to_markdown.py
│   │   ├── test_web_upload.py
│   │   └── fixtures/    # テスト用Excelファイル
│   ├── unit/            # 複雑なロジックのユニットテスト
│   │   ├── test_converter.py
│   │   ├── test_cleaner.py
│   │   └── test_validator.py
│   └── performance/     # パフォーマンステスト
│       └── test_large_files.py
│
└── docs/                # 追加ドキュメント
    ├── api.md           # ライブラリAPI文書
    ├── cli.md           # CLI使用方法
    └── web.md           # Web インターフェース使用方法
```

**構造の決定**:
- **Web + CLIハイブリッド**: CLIが主要インターフェース、Webは補完的UI
- **ライブラリファースト**: `src/xl2md/core/`がコアロジック、CLI/Webから独立
- **テスト構成**: 憲法で定義されたディレクトリ構造に従う
- **シンプルな依存関係**: 外部依存を最小限に抑え、標準ライブラリを優先

## 複雑さ追跡

> **憲法チェックに違反がある場合のみ記入**

*現時点では違反なし。すべての設計決定が憲法原則に準拠している。*

## Phase 0: リサーチと技術選定

### 調査項目

1. **Makitdownライブラリの調査**
   - APIとドキュメントの確認
   - Excel形式のサポート範囲
   - 空白処理のカスタマイズ可能性
   - 結合セルの処理方法

2. **Pythonパッケージング**
   - Poetryのセットアップとベストプラクティス
   - エントリーポイントの設定（CLIコマンド）
   - 開発依存関係と本番依存関係の分離

3. **ファイル処理**
   - 一時ファイル管理のベストプラクティス
   - 大きなファイル（50MB近く）のメモリ効率的な処理
   - Webアップロードのストリーミング処理

4. **エラーハンドリング**
   - Python例外階層の設計
   - 日本語エラーメッセージの実装パターン
   - ユーザーフレンドリーなエラー報告

**出力**: `research.md`（すべての技術選定の根拠と代替案を含む）

## Phase 1: 設計とコントラクト

### データモデル設計

**出力**: `data-model.md`

主要エンティティ:
1. **ExcelFile** - 入力ファイルの表現
2. **Worksheet** - 個別シートの表現
3. **Cell** - セルデータの表現
4. **MarkdownDocument** - 出力ドキュメントの表現
5. **ConversionJob** - 変換プロセスの状態管理

### APIコントラクト

**出力**: `contracts/api.yaml`（OpenAPI仕様）

#### コアライブラリAPI（Python）

```python
# src/xl2md/core/converter.py

class ExcelToMarkdownConverter:
    """
    ExcelファイルをMarkdown形式に変換するコアクラス

    憲法原則I（ライブラリファースト）に準拠
    """

    def __init__(self,
                 clean_whitespace: bool = True,
                 max_empty_rows: int = 1):
        """
        コンバーターを初期化

        Args:
            clean_whitespace: 空白クリーンアップを有効化
            max_empty_rows: 連続空行の最大数
        """
        pass

    def convert_file(self,
                     excel_path: str,
                     output_path: str) -> ConversionResult:
        """
        ExcelファイルをMarkdownに変換

        Args:
            excel_path: 入力Excelファイルパス
            output_path: 出力Markdownファイルパス

        Returns:
            ConversionResult: 変換結果（成功/失敗、統計情報）

        Raises:
            FileNotFoundError: 入力ファイルが存在しない
            InvalidExcelFileError: 無効なExcel形式
            FileSizeExceededError: 50MB上限超過
            ProtectedFileError: パスワード保護ファイル
        """
        pass
```

#### CLIインターフェース

```bash
# 基本的な変換
xl2md convert input.xlsx output.md

# オプション
xl2md convert input.xlsx output.md \
    --no-clean-whitespace \
    --max-empty-rows 2 \
    --verbose

# 複数ファイル
xl2md convert *.xlsx --output-dir ./markdown/

# JSON出力（スクリプト化用）
xl2md convert input.xlsx output.md --json
```

#### Web API（Flask）

```yaml
# GET /
- 説明: アップロードフォームを表示
- レスポンス: HTML

# POST /upload
- 説明: Excelファイルをアップロードして変換
- リクエスト: multipart/form-data
  - file: Excelファイル（必須、最大50MB）
- レスポンス: Markdownファイル（ダウンロード）
- エラー: 400（無効ファイル）、413（サイズ超過）、500（変換失敗）

# GET /health
- 説明: ヘルスチェック
- レスポンス: {"status": "ok", "version": "0.1.0"}
```

### クイックスタートガイド

**出力**: `quickstart.md`

5分で動作するデモンストレーションを提供:
1. Poetryでのインストール
2. CLIでの基本的な変換
3. Webインターフェースの起動
4. 初めてのExcel→Markdown変換

### エージェントコンテキスト更新

Claudeのコンテキストファイルに以下の技術情報を追加:
- Python 3.11+、Poetry、pytest
- Makitdown、openpyxl、Flask、Click
- プロジェクト構造とディレクトリレイアウト
- TDD必須、日本語コミュニケーション

## Phase 2: タスク生成（このコマンドの範囲外）

Phase 2は`/speckit.tasks`コマンドで処理される。このコマンドは以下を生成:
- `tasks.md` - 実装タスクのリスト
- 依存関係グラフ
- TDDサイクルごとにタスクを整理

## 次のステップ

1. ✅ **Phase 0完了**: `research.md`を生成（2026-02-17完了）
2. ✅ **Phase 1完了**: `data-model.md`、`contracts/api.yaml`、`quickstart.md`を生成（2026-02-17完了）
3. ✅ **エージェントコンテキスト更新**: `CLAUDE.md`を更新（2026-02-17完了）
4. ⏭️ **Phase 2（次）**: `/speckit.tasks`コマンドを実行してタスク生成

### Phase 2に進む準備

以下のコマンドでタスク生成フェーズに移行できます:

```bash
/speckit.tasks
```

このコマンドは以下を生成します:
- `tasks.md` - TDD順序で整理された実装タスク
- タスク依存関係グラフ
- 各タスクの受け入れ基準

---

**注意**: この計画は`/speckit.plan`コマンドによって生成されました。Phase 2（タスク生成）に進む前に、リサーチと設計の成果物をレビューしてください。
