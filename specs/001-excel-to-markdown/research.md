# 技術リサーチ: Excel to Markdown コンバーター

**日付**: 2026-02-17
**ブランチ**: 001-excel-to-markdown
**ステータス**: Phase 0完了

## 概要

このドキュメントは、Excel to Markdownコンバーターの実装に関する技術選定と調査結果をまとめたものです。

## 1. 変換パイプラインの設計

### 決定
**採用**: Markitdown（基本変換） + pandas（後処理加工）の2段階パイプライン

### 根拠
- **分離された責務**: Markitdownで基本変換、pandasで高度な加工
- **柔軟性**: pandasのDataFrame操作で複雑な整形が容易
- **パフォーマンス**: pandasの最適化されたデータ処理で効率的な加工
- **保守性**: 各段階が独立しており、テスト・デバッグが容易

### パイプライン構成

```
Excel File
    │
    ▼
[Markitdown]  ← 基本変換（テーブル構造の抽出）
    │
    ▼
Markdown (中間形式)
    │
    ▼
[pandas]      ← データ加工（空白削除、結合セル処理、整形）
    │
    ▼
Markdown (最終出力)
```

## 2. Makitdownライブラリの調査

### 決定
**採用**: `markitdown`ライブラリ（Microsoft製）を基本変換に使用

### 根拠
- **公式サポート**: Microsoft製のオープンソースライブラリ
- **包括的な変換**: Excel、Word、PowerPoint、PDFなど複数フォーマットをサポート
- **シンプルなAPI**: 数行のコードで変換が可能
- **アクティブなメンテナンス**: 定期的な更新とバグ修正
- **Pythonネイティブ**: Pythonで書かれており統合が容易

### API概要
```python
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("input.xlsx")
markdown_text = result.text_content
```

### サポート範囲
- ✅ .xlsx形式（Office Open XML）完全サポート
- ✅ 複数シートの処理
- ✅ テーブル形式の変換
- ✅ 基本的なデータ型（テキスト、数値、日付）

### 制限事項と対処
1. **空白処理**: markitdownは基本的な変換のみ。追加の空白クリーンアップロジックが必要
   - **対処**: 独自の`cleaner.py`モジュールで後処理
2. **結合セル**: 標準的な処理。カスタマイズが必要な場合は後処理
   - **対処**: 仕様に合わせて後処理で調整
3. **数式**: 計算値ではなく数式テキストが返される場合がある
   - **対処**: openpyxlで事前に値を取得するか、markitdownの動作を受け入れる

### 代替案の検討
| ライブラリ | 採用しなかった理由 |
|-----------|-------------------|
| `pandas` + `tabulate` のみ | Markitdownとの組み合わせの方が柔軟性が高い |
| `openpyxl` + 手動生成 | 実装コストが高い。Markdownフォーマット生成を自前で実装 |
| `python-docx` + 変換 | Excelネイティブではない。Word経由の変換は非効率 |

## 3. pandasによる後処理

### 決定
**採用**: pandas 2.0以降をMarkdown後処理に使用

### 根拠
- **強力なデータ操作**: DataFrame APIで複雑な整形が簡潔に記述可能
- **Excel統合**: openpyxlバックエンドでExcelファイルを直接読み込み可能
- **空白処理**: `dropna()`, `fillna()` で空白セルの処理が容易
- **テーブル操作**: 列の削除、行のフィルタリング、結合セル処理が直感的
- **パフォーマンス**: NumPyベースで大量データの処理が高速
- **標準ツール**: データ分析のデファクトスタンダード

### pandasの使用場面

```python
import pandas as pd

# 1. Excelファイルの読み込み（Markitdown補完用）
df = pd.read_excel("input.xlsx", sheet_name=None)  # 全シート読み込み

# 2. 空白行・列の削除
df_cleaned = df.dropna(how='all')  # 完全に空の行を削除
df_cleaned = df_cleaned.dropna(axis=1, how='all')  # 完全に空の列を削除

# 3. 連続空行の削除
# 2行以上の連続空行を1行に圧縮
df_cleaned = df_cleaned[~df_cleaned.index.to_series().diff().gt(1).cumsum().duplicated()]

# 4. 空白セルの処理
# 空白セルを左詰め（仕様要件FR-023）
df_cleaned = df_cleaned.apply(lambda row: pd.Series(row.dropna().tolist()), axis=1)

# 5. Markdownテーブルへの変換
markdown_table = df_cleaned.to_markdown(index=False)
```

### Markitdown vs pandas の役割分担

| 処理段階 | 担当 | 理由 |
|---------|------|------|
| Excel構造の解析 | Markitdown | 複数形式サポート、シート構造の抽出 |
| 基本的なMarkdown変換 | Markitdown | テーブル構文の生成 |
| 空白行・列の削除 | pandas | DataFrame操作で簡潔に記述可能 |
| 結合セルの処理 | pandas | 柔軟なセル値の操作 |
| 最終的な整形 | pandas | `to_markdown()` で最適化されたテーブル生成 |

### 処理フロー詳細

```python
# 1. Markitdownで基本変換
from markitdown import MarkItDown
md = MarkItDown()
result = md.convert("input.xlsx")
markdown_text = result.text_content

# 2. pandasで加工
# Excelファイルを直接pandasで読み込み直す
df = pd.read_excel("input.xlsx", sheet_name=0)

# 3. 空白クリーンアップ
df = df.dropna(how='all')  # 空行削除
df = df.dropna(axis=1, how='all')  # 空列削除

# 4. 結合セル処理（前方充填）
df = df.fillna(method='ffill', axis=1)

# 5. Markdownテーブル生成
cleaned_markdown = df.to_markdown(index=False)
```

### パフォーマンス考慮

- **メモリ効率**: DataFrameはNumPyベースで効率的
- **大ファイル対応**: チャンク読み込み (`chunksize`) で50MB対応
- **最適化**: `dtype` 指定でメモリ使用量を削減

```python
# チャンク処理（大ファイル対応）
chunks = pd.read_excel("large.xlsx", chunksize=1000)
for chunk in chunks:
    processed = process_chunk(chunk)
    # 処理...
```

### 代替案の検討

| ライブラリ | 採用しなかった理由 |
|-----------|-------------------|
| NumPy のみ | 低レベル過ぎる。DataFrameの方が直感的 |
| Polars | 新しく、pandasほど普及していない |
| tabulate | テーブル生成のみ。データ加工機能が弱い |

## 5. Pythonパッケージング（Poetry）

### 決定
**採用**: Poetry 1.7以降をパッケージ管理ツールとして使用

### 根拠
- **依存関係管理**: `poetry.lock`で決定論的なビルド
- **仮想環境統合**: 自動的に仮想環境を作成・管理
- **エントリーポイント**: CLIコマンドの設定が簡単
- **モダンな標準**: PEP 517/518準拠
- **ビルドとパブリッシュ**: PyPIへの公開が容易

### pyproject.toml構成
```toml
[tool.poetry]
name = "xl2md"
version = "0.1.0"
description = "ExcelファイルをMarkdownに変換するツール"
authors = ["Your Name <you@example.com>"]
readme = "README.md"
packages = [{include = "xl2md", from = "src"}]

[tool.poetry.dependencies]
python = "^3.11"
markitdown = "^0.0.1"
pandas = "^2.0.0"
openpyxl = "^3.1.2"
flask = "^3.0.0"
click = "^8.1.7"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-cov = "^4.1.0"
black = "^23.12.0"
flake8 = "^6.1.0"
mypy = "^1.7.0"

[tool.poetry.scripts]
xl2md = "xl2md.cli.main:cli"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

### エントリーポイント設定
- **CLIコマンド**: `xl2md`コマンドを`xl2md.cli.main:cli`にマッピング
- **インストール後**: `poetry install`で`xl2md`コマンドが使用可能

### 代替案の検討
| ツール | 採用しなかった理由 |
|--------|-------------------|
| `pip` + `requirements.txt` | ロックファイルがない。依存関係の再現性が低い |
| `pipenv` | Poetryより機能が少ない。コミュニティサポートが減少 |
| `conda` | 科学計算向け。このプロジェクトには過剰 |

## 6. ファイル処理

### 決定
- **一時ファイル**: Python標準ライブラリの`tempfile`モジュール
- **大ファイル処理**: ストリーミングとチャンク処理
- **Webアップロード**: Flask-WTFでセキュアなファイルアップロード

### 一時ファイル管理
```python
import tempfile
from pathlib import Path

def process_upload(upload_file):
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix='.xlsx'
    ) as tmp_file:
        upload_file.save(tmp_file.name)
        result = convert_excel(tmp_file.name)
        Path(tmp_file.name).unlink()  # 明示的に削除
        return result
```

**根拠**:
- **標準ライブラリ**: 外部依存なし
- **クロスプラットフォーム**: OS間で移植可能
- **セキュリティ**: `NamedTemporaryFile`は安全なファイル名生成

### 大ファイル処理（50MB近く）
**戦略**:
1. **ファイルサイズチェック**: アップロード前に検証
2. **ストリーミング読み取り**: メモリに全体をロードしない
3. **プログレス表示**: 長時間処理の進捗を報告

```python
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

def validate_file_size(file_path: str) -> None:
    size = Path(file_path).stat().st_size
    if size > MAX_FILE_SIZE:
        raise FileSizeExceededError(
            f"ファイルサイズが上限（50MB）を超えています: {size / 1024 / 1024:.1f}MB"
        )
```

### Webアップロードのセキュリティ
```python
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'xlsx'}

def allowed_file(filename: str) -> bool:
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
```

**根拠**:
- **secure_filename**: パストラバーサル攻撃を防ぐ
- **拡張子検証**: 不正なファイルタイプを拒否
- **MIMEタイプチェック**: 追加の検証レイヤー

## 7. エラーハンドリング

### 決定
カスタム例外階層を実装し、日本語エラーメッセージを提供

### 例外階層
```python
# src/xl2md/core/exceptions.py

class XL2MDError(Exception):
    """すべてのxl2md例外の基底クラス"""
    pass

class FileNotFoundError(XL2MDError):
    """入力ファイルが存在しない"""
    pass

class InvalidExcelFileError(XL2MDError):
    """無効なExcelファイル形式"""
    pass

class FileSizeExceededError(XL2MDError):
    """ファイルサイズが上限を超過"""
    pass

class ProtectedFileError(XL2MDError):
    """パスワード保護されたファイル"""
    pass

class ConversionError(XL2MDError):
    """変換処理中のエラー"""
    pass
```

### 日本語エラーメッセージパターン
```python
def convert_file(excel_path: str) -> str:
    try:
        # 変換ロジック
        pass
    except FileNotFoundError:
        raise XL2MDError(
            f"エラー: ファイルが見つかりません - {excel_path}\n"
            f"ヒント: ファイルパスが正しいか確認してください"
        )
    except InvalidExcelFileError:
        raise XL2MDError(
            f"エラー: 無効なExcelファイル - {excel_path}\n"
            f"ヒント: .xlsx形式のファイルを指定してください"
        )
```

**根拠**:
- **憲法原則V**: すべてのメッセージを日本語で
- **ユーザーフレンドリー**: エラー + ヒントの組み合わせ
- **デバッグ可能**: コンテキスト情報を含む

### CLI終了コード
```python
# 成功
EXIT_SUCCESS = 0

# 一般的なエラー
EXIT_GENERAL_ERROR = 1

# ファイルが見つからない
EXIT_FILE_NOT_FOUND = 2

# 無効な入力
EXIT_INVALID_INPUT = 3

# ファイルサイズ超過
EXIT_FILE_TOO_LARGE = 4
```

## 8. テスト戦略

### 決定
pytest + 憲法で定義されたテスト構造

### テストタイプと配置
```
tests/
├── contract/           # ライブラリAPIとCLIコントラクト
│   ├── test_core_api.py
│   └── test_cli_interface.py
├── integration/        # エンドツーエンド
│   ├── test_excel_to_markdown.py
│   ├── test_web_upload.py
│   └── fixtures/
│       ├── simple.xlsx
│       ├── multi_sheet.xlsx
│       ├── large.xlsx
│       └── merged_cells.xlsx
├── unit/              # ユニットテスト
│   ├── test_converter.py
│   ├── test_cleaner.py
│   └── test_validator.py
└── performance/       # パフォーマンス
    └── test_large_files.py
```

### pytest設定
```ini
# pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    --verbose
    --cov=src/xl2md
    --cov-report=html
    --cov-report=term-missing
```

## 9. ロギングと観測可能性

### 決定
Python標準`logging`モジュール + 構造化ログ

### ロギング設定
```python
import logging

def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO

    logging.basicConfig(
        level=level,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

# 使用例
logger = logging.getLogger(__name__)
logger.info("変換を開始します: %s", excel_path)
logger.debug("シート数: %d", sheet_count)
logger.warning("警告: 画像が検出されましたが無視されます")
logger.error("エラー: 変換に失敗しました - %s", error)
```

**根拠**:
- **憲法原則VI**: テキストベースの観測可能性
- **標準ライブラリ**: 外部依存なし
- **日本語メッセージ**: すべてのログを日本語で

## 11. フロントエンド技術選定（Svelte + TypeScript + Svelte Material UI）

### 決定
**採用**: Svelte 5 + TypeScript 5.3+ + Svelte Material UI (SMUI) v8 + Vite 5

### 根拠
- **Svelte 5**: コンパイラベースのフレームワーク。Runtime不要で軽量。リアクティブUIを最小限のコードで実現
- **TypeScript**: 型安全性による開発効率向上とバグ早期発見
- **SMUI v8**: Svelte専用のMaterial Design実装。Svelte 5と完全互換
- **Vite 5**: 高速なHMR（Hot Module Replacement）と最適化されたビルド

### Material UIとSvelteの関係
「Material UI」はReact向けのライブラリだが、Svelte向けには **Svelte Material UI (SMUI)** が対応する:
- リポジトリ: [hperrin/svelte-material-ui](https://github.com/hperrin/svelte-material-ui)
- SMUI v8 → Svelte 5 対応（最新版）
- 3,000以上のプロジェクトで使用

### 使用するSMUIコンポーネント

| 用途 | コンポーネント |
|------|--------------|
| ファイルアップロードボタン | `@smui/button` |
| 進捗インジケーター | `@smui/linear-progress` |
| 成功/エラー通知 | `@smui/snackbar` |
| コンテナ | `@smui/card` |
| ドラッグ&ドロップ | カスタム実装（HTML5 drag-drop API）|

### フロントエンドプロジェクト初期化
```bash
# Vite + Svelte + TypeScript テンプレートで初期化
npm create vite@latest frontend -- --template svelte-ts
cd frontend
npm install

# SMUI コンポーネントをインストール
npm install --save-dev @smui/button @smui/snackbar @smui/linear-progress @smui/card
```

### Svelte → Flask 連携パターン

```typescript
// frontend/src/lib/api.ts
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

// XHR でアップロード進捗を追跡
export function uploadExcel(
  file: File,
  onProgress: (percent: number) => void
): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();

    xhr.upload.addEventListener('progress', (e) => {
      if (e.lengthComputable) {
        onProgress((e.loaded / e.total) * 100);
      }
    });

    xhr.addEventListener('load', () => {
      if (xhr.status === 200) {
        resolve(xhr.response);
      } else {
        const err = JSON.parse(xhr.responseText);
        reject(new Error(err.error || '変換に失敗しました'));
      }
    });

    xhr.addEventListener('error', () => reject(new Error('ネットワークエラー')));

    const formData = new FormData();
    formData.append('file', file);
    xhr.open('POST', `${API_BASE}/convert`);
    xhr.responseType = 'blob';
    xhr.send(formData);
  });
}
```

### 開発環境の二重サーバー構成
```bash
# ターミナル1: Flask バックエンド（http://localhost:5000）
docker-compose up

# ターミナル2: Vite フロントエンド（http://localhost:5173）
cd frontend && npm run dev
```

### 代替案の検討
| ライブラリ | 採用しなかった理由 |
|-----------|-------------------|
| React + MUI | Svelteの方が軽量・コード量が少ない。ユーザー指定 |
| Vue + Vuetify | ユーザー指定でSvelteが明示された |
| SvelteKit | SSR不要のSPAのためVite+Svelteで十分。シンプルさを優先 |
| Jinja2テンプレート（Flask内蔵） | 型安全性・コンポーネント分離・リアクティブUIが欠如 |

## 10. Webフレームワーク（Flask）

### 決定
Flask 3.0以降を使用

### 根拠
- **シンプルさ**: マイクロフレームワーク、必要最小限の機能
- **軽量**: このプロジェクトの要件に最適
- **広く使用**: 豊富なドキュメントとコミュニティ
- **拡張性**: 必要に応じてプラグインを追加可能

### 基本的なFlaskアプリ構造
```python
# src/xl2md/web/app.py
from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return "ファイルが選択されていません", 400

    file = request.files['file']
    if file.filename == '':
        return "ファイル名が空です", 400

    # 変換処理
    # ...

    return send_file(output_path, as_attachment=True)
```

### 代替案の検討
| フレームワーク | 採用しなかった理由 |
|---------------|-------------------|
| FastAPI | 非同期処理が不要。ファイル変換は同期処理で十分 |
| Django | 過剰な機能。ORMやadminパネルは不要 |
| Streamlit | インタラクティブなダッシュボード向け。単純なアップロードには過剰 |

## まとめ

### 主要な技術スタック
| カテゴリ | 採用技術 | バージョン |
|---------|---------|-----------|
| 言語 | Python | 3.11+ |
| 変換ライブラリ | markitdown | latest |
| データ加工 | pandas | 2.0+ |
| Excel読み取り | openpyxl | 3.1+ |
| Webフレームワーク | Flask | 3.0+ |
| CLIフレームワーク | Click | 8.1+ |
| パッケージ管理 | Poetry | 1.7+ |
| テスト | pytest | 7.4+ |

### 未解決の問題
なし - すべての技術選定が完了

## 11. Docker開発環境

### 決定
**採用**: Docker + docker-composeによる開発・実行環境の構築

### 根拠
- **環境の一貫性**: 開発、テスト、本番環境を同一に保つ
- **依存関係の分離**: ホストシステムを汚染せずにPython環境を管理
- **容易なセットアップ**: `docker-compose up`一つで環境が起動
- **ポータビリティ**: 異なるOS（Windows, Mac, Linux）で同じ動作を保証
- **スケーラビリティ**: 将来的に複数サービス（データベース、キャッシュ等）の追加が容易

### Docker構成

#### Dockerfile
```dockerfile
# Dockerfile
FROM python:3.11-slim

# 作業ディレクトリの設定
WORKDIR /app

# システム依存関係のインストール
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Poetryのインストール
RUN pip install --no-cache-dir poetry==1.7.1

# プロジェクトファイルのコピー
COPY pyproject.toml poetry.lock* ./

# 依存関係のインストール
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi

# アプリケーションコードのコピー
COPY src/ ./src/
COPY tests/ ./tests/

# アップロードと出力用ディレクトリ
RUN mkdir -p /app/uploads /app/outputs

# ポートの公開（Webインターフェース用）
EXPOSE 5000

# デフォルトコマンド（CLIモード）
CMD ["python", "-m", "xl2md.cli.main"]
```

#### docker-compose.yml
```yaml
# docker-compose.yml
version: '3.8'

services:
  xl2md:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: xl2md-app
    ports:
      - "5000:5000"
    volumes:
      # ソースコードのマウント（開発時のホットリロード用）
      - ./src:/app/src
      - ./tests:/app/tests
      # データボリューム
      - ./uploads:/app/uploads
      - ./outputs:/app/outputs
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
      - MAX_FILE_SIZE=52428800  # 50MB
      - UPLOAD_DIR=/app/uploads
      - OUTPUT_DIR=/app/outputs
    command: python -m flask --app src.xl2md.web.app run --host 0.0.0.0 --port 5000

  # CLIモード用の設定
  xl2md-cli:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: xl2md-cli
    volumes:
      - ./uploads:/app/uploads
      - ./outputs:/app/outputs
    entrypoint: ["xl2md"]
    profiles:
      - cli  # docker-compose --profile cli up で起動
```

### 使用方法

#### Webインターフェースの起動
```bash
# ビルドと起動
docker-compose up --build

# バックグラウンドで起動
docker-compose up -d

# ログの確認
docker-compose logs -f

# 停止
docker-compose down
```

#### CLIモードの使用
```bash
# CLIコンテナで変換を実行
docker-compose run --rm xl2md-cli convert /app/uploads/file.xlsx -o /app/outputs/output.md

# または、ボリュームマウントを使用
docker run --rm -v $(pwd)/data:/app/uploads xl2md xl2md convert /app/uploads/file.xlsx
```

#### 開発モード
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  xl2md:
    extends:
      file: docker-compose.yml
      service: xl2md
    volumes:
      # 開発時はソースコードをリアルタイムでマウント
      - ./src:/app/src:ro
      - ./tests:/app/tests:ro
      - ./pyproject.toml:/app/pyproject.toml:ro
    command: python -m flask --app src.xl2md.web.app run --host 0.0.0.0 --port 5000 --reload
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
```

起動コマンド:
```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

### マルチステージビルド（本番用）

```dockerfile
# Dockerfile.prod
# ビルドステージ
FROM python:3.11-slim as builder

WORKDIR /app

RUN pip install --no-cache-dir poetry==1.7.1

COPY pyproject.toml poetry.lock ./
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes

# 実行ステージ
FROM python:3.11-slim

WORKDIR /app

# ビルドステージから依存関係をコピー
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションコードのみコピー
COPY src/ ./src/

RUN mkdir -p /app/uploads /app/outputs

EXPOSE 5000

# Gunicornで本番実行
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "src.xl2md.web.app:app"]
```

### 代替案の検討
| 方法 | 採用しなかった理由 |
|------|-------------------|
| ホスト環境に直接インストール | 環境の一貫性が保証されない。依存関係の競合リスク |
| 仮想環境のみ（venv/Poetry） | Dockerの方が完全な環境分離を提供。デプロイが容易 |
| Kubernetes | 単一アプリケーションには過剰。docker-composeで十分 |
| Podman | Dockerとほぼ同じだが、エコシステムが小さい |

### ボリューム管理

```yaml
# 名前付きボリュームを使用する場合
volumes:
  uploads:
  outputs:

services:
  xl2md:
    volumes:
      - uploads:/app/uploads
      - outputs:/app/outputs
```

**利点**:
- データの永続化
- コンテナ削除後もデータが残る
- バックアップが容易

### ヘルスチェック

```yaml
services:
  xl2md:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### 次のステップ
Phase 1（設計）に進み、データモデルとAPIコントラクトを定義する。
