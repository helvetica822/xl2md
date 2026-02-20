# クイックスタートガイド: xl2md

**所要時間**: 5分
**対象**: Python 3.11以降がインストールされている環境

## 概要

このガイドでは、xl2mdを使用してExcelファイルをMarkdownに変換する方法を学びます。

## 前提条件

- Docker および docker-compose（推奨）
- または Python 3.11以降 + Poetry 1.7以降

## 1. インストール

### Option A: Docker（推奨）

```bash
# リポジトリをクローン
git clone https://github.com/your-org/xl2md.git
cd xl2md

# Dockerイメージをビルドして起動
docker-compose up --build
```

#### Dockerの利点
- 環境構築が不要（Pythonのインストール不要）
- 依存関係が自動的に解決される
- 開発・本番環境の一貫性が保証される
- クロスプラットフォーム対応（Windows/Mac/Linux）

### Option B: Poetry

```bash
# リポジトリをクローン
git clone https://github.com/your-org/xl2md.git
cd xl2md

# 依存関係をインストール
poetry install

# 仮想環境を有効化
poetry shell
```

### Option C: pip

```bash
# リポジトリをクローン
git clone https://github.com/your-org/xl2md.git
cd xl2md

# 仮想環境を作成
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# インストール
pip install -e .
```

## 2. CLIで基本的な変換

### Docker使用時のCLI

```bash
# ファイルをuploadsディレクトリに配置
cp /path/to/your/file.xlsx ./uploads/

# CLIコンテナで変換を実行
docker-compose run --rm xl2md-cli convert /app/uploads/file.xlsx -o /app/outputs/output.md

# 変換結果はoutputsディレクトリに出力される
cat ./outputs/output.md
```

または、ワンライナーで:
```bash
# カレントディレクトリのファイルを直接変換
docker run --rm -v $(pwd):/app/data xl2md xl2md convert /app/data/file.xlsx /app/data/output.md
```

### シンプルな変換（Poetry/pip使用時）

```bash
# 単一ファイルを変換
xl2md convert input.xlsx output.md
```

実行結果:
```
変換を開始します: input.xlsx
シート 'Sheet1' を処理中... 完了
シート 'Sheet2' を処理中... 完了
変換完了: output.md (2.3KB)
処理時間: 0.45秒
```

### オプションを使った変換

```bash
# 空白クリーンアップを無効化
xl2md convert input.xlsx output.md --no-clean-whitespace

# 連続空行の最大数を指定
xl2md convert input.xlsx output.md --max-empty-rows 2

# 詳細ログを表示
xl2md convert input.xlsx output.md --verbose

# JSON形式で結果を出力（スクリプト化用）
xl2md convert input.xlsx output.md --json
```

JSON出力例:
```json
{
  "status": "completed",
  "input_file": "input.xlsx",
  "output_file": "output.md",
  "statistics": {
    "sheets_processed": 2,
    "rows_processed": 150,
    "cells_processed": 1200,
    "empty_rows_removed": 15,
    "empty_cols_removed": 3,
    "processing_time_ms": 450.2
  },
  "warnings": [
    "シート 'Sheet2' に画像が検出されましたが無視されます"
  ]
}
```

### 複数ファイルの一括変換

```bash
# カレントディレクトリのすべての.xlsxファイルを変換
xl2md convert *.xlsx --output-dir ./markdown/

# 特定のディレクトリ内のファイルを変換
xl2md convert ./data/*.xlsx --output-dir ./output/
```

## 3. Webインターフェースの起動

### Docker使用時（推奨）

```bash
# バックエンド（Flask）を起動
docker-compose up -d

# ログを確認
docker-compose logs -f xl2md
```

実行結果:
```
xl2md-app  | xl2md Webインターフェースを起動しています...
xl2md-app  |  * Running on http://0.0.0.0:5000
xl2md-app  |  * Debug mode: on
xl2md-app  | APIサーバー起動: http://localhost:5000
```

停止:
```bash
docker-compose down
```

### フロントエンド（Svelte）の開発起動

```bash
# フロントエンドディレクトリに移動
cd frontend

# 依存関係をインストール（初回のみ）
npm install

# 開発サーバーを起動（http://localhost:5173）
npm run dev
```

実行結果:
```
  VITE v5.x.x  ready in 234 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

### ブラウザでアクセス

1. バックエンド（Docker）と フロントエンド（npm run dev）が両方起動していることを確認
2. ブラウザで `http://localhost:5173` を開く
3. ExcelファイルをドラッグするかUploadボタンをクリック
4. Excelファイル（.xlsx）を選択
5. 「変換」ボタンをクリック
6. Markdownファイルが自動的にダウンロードされます

### フロントエンドのビルド（本番用）

```bash
cd frontend
npm run build  # dist/ ディレクトリにビルド成果物が出力される
```

## 4. 初めての変換（完全な例）

### サンプルExcelファイルの作成

テスト用のExcelファイル `sample.xlsx` を作成します:

| 名前 | 年齢 | 職業 |
|------|------|------|
| 田中太郎 | 30 | エンジニア |
| 鈴木花子 | 28 | デザイナー |
| 佐藤次郎 | 35 | マネージャー |

### 変換を実行

```bash
xl2md convert sample.xlsx sample.md --verbose
```

### 出力結果（sample.md）

```markdown
## Sheet1

| 名前 | 年齢 | 職業 |
|------|------|------|
| 田中太郎 | 30 | エンジニア |
| 鈴木花子 | 28 | デザイナー |
| 佐藤次郎 | 35 | マネージャー |
```

## 5. トラブルシューティング

### よくあるエラーと対処法

#### エラー: `ファイルが見つかりません`

```bash
$ xl2md convert missing.xlsx output.md
エラー: ファイルが見つかりません - missing.xlsx
ヒント: ファイルパスが正しいか確認してください
```

**対処法**: ファイルパスを確認し、ファイルが存在することを確認してください。

#### エラー: `ファイルサイズが上限を超えています`

```bash
$ xl2md convert huge.xlsx output.md
エラー: ファイルサイズが上限（50MB）を超えています: 75.5MB
ヒント: ファイルサイズを縮小するか、複数のファイルに分割してください
```

**対処法**: ファイルを分割するか、不要なシート・データを削除してください。

#### エラー: `パスワード保護されたファイル`

```bash
$ xl2md convert protected.xlsx output.md
エラー: パスワード保護されたファイルはサポートされていません
ヒント: Excelでファイルを開き、パスワード保護を解除してから再試行してください
```

**対処法**: Excelでファイルを開き、パスワード保護を解除してください。

#### エラー: `無効なExcelファイル`

```bash
$ xl2md convert document.xls output.md
エラー: サポートされていない形式です: .xls
ヒント: .xlsx形式のファイルを指定してください
```

**対処法**: Excelで `.xls` ファイルを開き、`.xlsx` 形式で保存してください。

## 6. ヘルプとドキュメント

### コマンドラインヘルプ

```bash
# 全般的なヘルプ
xl2md --help

# 特定のコマンドのヘルプ
xl2md convert --help
xl2md web --help
```

### バージョン確認

```bash
xl2md --version
# 出力: xl2md, version 0.1.0
```

### 詳細ドキュメント

- **APIドキュメント**: `docs/api.md`
- **CLI使用方法**: `docs/cli.md`
- **Webインターフェース**: `docs/web.md`
- **コントリビューティングガイド**: `CONTRIBUTING.md`

## 7. 次のステップ

### ライブラリとして使用

PythonコードからxI2mdを直接使用できます:

```python
from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import XL2MDError

# コンバーターを初期化（Markitdown + pandas パイプライン）
converter = ExcelToMarkdownConverter(
    clean_whitespace=True,
    max_empty_rows=1
)

# 変換を実行
try:
    result = converter.convert_file(
        excel_path="input.xlsx",
        output_path="output.md"
    )
    print(f"変換完了: {result.output_path}")
    print(f"Markitdownステージ: {result.pipeline.markitdown_stage.processing_time_ms:.2f}ms")
    print(f"pandasステージ: {result.pipeline.pandas_stage.processing_time_ms:.2f}ms")
    print(f"合計処理時間: {result.processing_time_ms:.2f}ms")
except XL2MDError as e:
    print(f"エラー: {e}")
```

### 高度な使用例

#### pandas による高度なカスタム加工

変換パイプラインのpandasステージをカスタマイズできます:

```python
from xl2md.core.processor import PandasProcessor
import pandas as pd

# カスタムプロセッサーを作成
processor = PandasProcessor()

# Excel読み込み
df = pd.read_excel("input.xlsx")

# カスタム加工
# 1. 特定の列のみを抽出
df_filtered = df[['名前', '年齢', '職業']]

# 2. 条件フィルタリング
df_filtered = df_filtered[df_filtered['年齢'] >= 30]

# 3. ソート
df_filtered = df_filtered.sort_values('年齢', ascending=False)

# 4. 空白クリーンアップ
df_cleaned = processor.clean_dataframe(df_filtered)

# 5. Markdownテーブル生成
markdown_table = df_cleaned.to_markdown(index=False)
print(markdown_table)
```

#### カスタム空白クリーンアップ

```python
from xl2md.core.cleaner import WhitespaceCleaner

cleaner = WhitespaceCleaner(
    max_empty_rows=2,
    remove_trailing_cols=True,
    normalize_spaces=True
)

cleaned_content = cleaner.clean(markdown_text)
```

#### バッチ処理スクリプト

```python
from pathlib import Path
from xl2md.core.converter import ExcelToMarkdownConverter

def batch_convert(input_dir: str, output_dir: str):
    """ディレクトリ内のすべてのExcelファイルを変換"""
    converter = ExcelToMarkdownConverter()
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    for excel_file in input_path.glob("*.xlsx"):
        output_file = output_path / f"{excel_file.stem}.md"
        print(f"変換中: {excel_file.name}")

        try:
            converter.convert_file(
                str(excel_file),
                str(output_file)
            )
            print(f"  → 完了: {output_file.name}")
        except Exception as e:
            print(f"  → エラー: {e}")

# 使用例
batch_convert("./excel_files", "./markdown_output")
```

## まとめ

おめでとうございます！xl2mdの基本的な使い方を学びました。

学んだこと:
- ✅ インストール方法（Poetry / pip）
- ✅ CLIでの基本的な変換
- ✅ Webインターフェースの起動
- ✅ トラブルシューティング
- ✅ ライブラリとしての使用

## サポート

問題が発生した場合:
- GitHubでIssueを作成: https://github.com/your-org/xl2md/issues
- ドキュメントを確認: https://xl2md.readthedocs.io
- コミュニティに質問: https://github.com/your-org/xl2md/discussions

---

**次のステップ**: 詳細なドキュメントで高度な機能を学びましょう！
