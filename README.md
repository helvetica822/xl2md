# xl2md - Excel to Markdown コンバーター

ExcelファイルをMarkdown形式に変換するツールです。CLIとWebインターフェースの両方を提供します。

## 機能

- Excel（.xlsx）ファイルをMarkdownテーブル形式に変換
- 複数シートを1つのMarkdownファイルに統合
- 空白行・空列・末尾空白の自動クリーンアップ
- 結合セル処理（値のあるセルのみ保持）
- 空白セルの左詰め（`--aggressive-cleanup`オプション）
- CLIとWebインターフェースの両方を提供

## インストール

### Dockerを使用（推奨）

```bash
# リポジトリをクローン
git clone <repository-url>
cd xl2md

# Dockerで起動
docker-compose up --build
```

APIサーバーが `http://localhost:5000` で起動します。

### ローカルインストール

```bash
# Poetryでインストール
pip install poetry
poetry install

# CLIコマンドの確認
xl2md --help
```

## 使用方法

### CLIコマンド

#### 基本的な変換

```bash
# シンプルな変換
xl2md convert input.xlsx

# 出力ファイルを指定
xl2md convert input.xlsx --output output.md

# 詳細ログを表示
xl2md convert input.xlsx --verbose
```

#### 高度なオプション

```bash
# 空白クリーンアップを無効にする
xl2md convert input.xlsx --no-clean-whitespace

# 連続空行の許容数を変更（デフォルト: 1）
xl2md convert input.xlsx --max-empty-rows 2

# 高度なクリーンアップを有効にする（空白セル左詰めなど）
xl2md convert input.xlsx --aggressive-cleanup

# JSON形式で結果を出力
xl2md convert input.xlsx --json
```

#### Webサーバー起動

```bash
# デフォルト設定で起動（0.0.0.0:5000）
xl2md web

# ポートを指定して起動
xl2md web --port 8080

# デバッグモードで起動
xl2md web --debug
```

### Webインターフェース

フロントエンドはSvelte + TypeScript + Svelte Material UI（SMUI）で構築されています。

#### 開発環境の起動

```bash
# バックエンドを起動（別ターミナル）
xl2md web --debug

# フロントエンドを起動
cd frontend
npm install
npm run dev
```

ブラウザで `http://localhost:5173` にアクセスすると、ファイルアップロードUIが表示されます。

#### フロントエンドのビルド

```bash
cd frontend
npm run build
# dist/ ディレクトリにビルド成果物が生成されます
```

### Docker Compose

```bash
# 本番環境
docker-compose up --build

# 開発環境（ソースコードのリアルタイムマウント）
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

## API

### POST /api/convert

ExcelファイルをMarkdownに変換します。

**リクエスト**:
- `Content-Type: multipart/form-data`
- フィールド: `file` (.xlsxファイル)

**レスポンス**:
- 成功: `200 OK` + Markdownファイル（`Content-Type: text/markdown`）
- エラー: JSONエラーレスポンス

```bash
# curlでの使用例
curl -X POST http://localhost:5000/api/convert \
  -F "file=@input.xlsx" \
  --output output.md
```

### GET /health

サービスのヘルスチェック。

```bash
curl http://localhost:5000/health
# {"service": "xl2md", "status": "ok", "version": "0.1.0"}
```

## 開発

### テストの実行

```bash
# 全テストを実行
pytest

# カバレッジ付きで実行
pytest --cov=src/xl2md --cov-report=html

# 特定のテストカテゴリのみ
pytest tests/unit/
pytest tests/integration/
pytest tests/performance/
```

### コード品質チェック

```bash
# フォーマット
black src/ tests/

# リント
flake8 src/ tests/

# 型チェック
mypy src/
```

## プロジェクト構成

```text
src/xl2md/          # Python バックエンド
├── core/           # コアライブラリ（Flask・CLI非依存）
│   ├── converter.py  # ExcelToMarkdownConverter
│   ├── processor.py  # PandasProcessor
│   ├── cleaner.py    # WhitespaceCleaner
│   ├── validator.py  # FileValidator
│   └── exceptions.py # 例外定義
├── web/            # Flask Webアプリ
│   ├── app.py
│   ├── config.py
│   ├── errors.py
│   └── api/routes.py
└── cli/            # Click CLI
    └── main.py

frontend/           # Svelte + TypeScript フロントエンド
├── src/
│   ├── App.svelte
│   ├── lib/api.ts
│   └── components/
└── package.json

tests/              # テストスイート
├── unit/
├── integration/
├── contract/
└── performance/
```

## ライセンス

MIT License
