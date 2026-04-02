# CLIリファレンス

xl2md コマンドラインインターフェースの完全なリファレンスです。

## コマンド一覧

```
xl2md [--version] [--help]
xl2md convert [OPTIONS] INPUT_FILE
xl2md web [OPTIONS]
```

---

## xl2md convert

ExcelファイルをMarkdownに変換します。

### 書式

```bash
xl2md convert [OPTIONS] INPUT_FILE
```

### 引数

| 引数 | 必須 | 説明 |
|---|---|---|
| `INPUT_FILE` | ✓ | 変換するExcelファイルのパス（.xlsx形式） |

### オプション

| オプション | 短縮形 | デフォルト | 説明 |
|---|---|---|---|
| `--output PATH` | `-o` | 入力ファイルと同名の.md | 出力ファイルパス |
| `--verbose` | `-v` | `False` | 詳細ログを表示する |
| `--json` | - | `False` | 結果をJSON形式で出力する |
| `--no-clean-whitespace` | - | `False` | 空白クリーンアップを無効にする |
| `--max-empty-rows INT` | - | `1` | 許容する最大連続空行数 |
| `--aggressive-cleanup` | - | `False` | 高度なクリーンアップを有効にする |
| `--help` | - | - | ヘルプを表示する |

### 終了コード

| コード | 説明 |
|---|---|
| `0` | 変換成功 |
| `1` | 変換失敗（エラーメッセージを stderr に出力） |

### 使用例

#### 基本的な変換

```bash
# 出力ファイルを自動命名（input.xlsx → input.md）
xl2md convert input.xlsx

# 出力ファイルを指定
xl2md convert input.xlsx --output output.md
xl2md convert input.xlsx -o output.md
```

#### ログ出力

```bash
# 詳細ログを表示（DEBUG レベル）
xl2md convert input.xlsx --verbose
xl2md convert input.xlsx -v
```

#### JSON出力（スクリプト連携用）

```bash
# 成功時
xl2md convert input.xlsx --json
# 出力例:
# {
#   "status": "completed",
#   "input_file": "input.xlsx",
#   "output_file": "input.md",
#   "statistics": {
#     "output_size_bytes": 1234
#   },
#   "warnings": []
# }

# 失敗時（stderr に出力）
xl2md convert invalid.txt --json
# エラー出力例:
# {
#   "status": "failed",
#   "input_file": "invalid.txt",
#   "error": "..."
# }
```

#### 空白クリーンアップオプション

```bash
# 空白クリーンアップを無効にする
xl2md convert input.xlsx --no-clean-whitespace

# 連続空行を最大2行まで許容する（デフォルト: 1行）
xl2md convert input.xlsx --max-empty-rows 2

# 高度なクリーンアップを有効にする
# - 空白セルを左詰め（FR-023）
xl2md convert input.xlsx --aggressive-cleanup
```

---

## xl2md web

FlaskによるWebサーバーを起動します。

### 書式

```bash
xl2md web [OPTIONS]
```

### オプション

| オプション | デフォルト | 説明 |
|---|---|---|
| `--host TEXT` | `0.0.0.0` | バインドするホストアドレス |
| `--port INT` | `5000` | ポート番号 |
| `--debug` | `False` | デバッグモードで起動する |
| `--help` | - | ヘルプを表示する |

### 使用例

```bash
# デフォルト設定で起動
xl2md web

# ポートを指定して起動
xl2md web --port 8080

# ローカルホストのみに公開して起動
xl2md web --host 127.0.0.1 --port 5000

# デバッグモード（ファイル変更時に自動リロード）
xl2md web --debug
```

### APIエンドポイント

Webサーバー起動後に利用できるAPIエンドポイント:

#### POST /api/convert

ExcelファイルをMarkdownに変換します。

```bash
# curlでの使用例
curl -X POST http://localhost:5000/api/convert \
  -F "file=@input.xlsx" \
  --output output.md
```

#### GET /health

サービスのヘルスチェック。

```bash
curl http://localhost:5000/health
# {"service": "xl2md", "status": "ok", "version": "0.1.0"}
```

---

## バージョン確認

```bash
xl2md --version
# xl2md, version 0.1.0
```

---

## エラーメッセージ

| エラーコード | 説明 | 対処方法 |
|---|---|---|
| `NO_FILE_SELECTED` | ファイルが選択されていない | ファイルを指定してください |
| `EMPTY_FILENAME` | ファイル名が空 | 有効なファイル名を指定してください |
| `INVALID_FORMAT` | .xlsx形式でない | .xlsxファイルを使用してください |
| `FILE_TOO_LARGE` | ファイルサイズが50MB超過 | 50MB以下のファイルを使用してください |
| `PROTECTED_FILE` | パスワード保護されたファイル | 保護を解除してから変換してください |
| `CONVERSION_ERROR` | 変換処理エラー | ファイルの内容を確認してください |
