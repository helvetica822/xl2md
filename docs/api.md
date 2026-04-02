# API リファレンス

xl2md コアライブラリのPython APIリファレンスです。

## ExcelToMarkdownConverter

ExcelファイルをMarkdownに変換するメインクラス。

**モジュール**: `xl2md.core.converter`

### コンストラクタ

```python
ExcelToMarkdownConverter(
    clean_whitespace: bool = True,
    max_empty_rows: int = 1,
    aggressive_cleanup: bool = False,
)
```

**パラメータ**:

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `clean_whitespace` | `bool` | `True` | 空白クリーンアップを有効にするか |
| `max_empty_rows` | `int` | `1` | 許容する最大連続空行数 |
| `aggressive_cleanup` | `bool` | `False` | 高度なクリーンアップ（空白セル左詰め等）を有効にするか |

### メソッド

#### convert_file(excel_path, output_path) -> str

ExcelファイルをMarkdownに変換してファイルに書き出す。

```python
converter = ExcelToMarkdownConverter()
result = converter.convert_file("input.xlsx", "output.md")
```

**パラメータ**:
- `excel_path: str` - 入力Excelファイルのパス
- `output_path: str` - 出力Markdownファイルのパス

**戻り値**: `str` - 変換済みMarkdown文字列

**例外**: `XL2MDError` のサブクラス（バリデーションエラー・変換エラー）

#### convert_string(excel_path) -> str

ExcelファイルをMarkdown文字列に変換する（ファイル出力なし）。

```python
converter = ExcelToMarkdownConverter()
markdown = converter.convert_string("input.xlsx")
```

**パラメータ**:
- `excel_path: str` - 入力Excelファイルのパス

**戻り値**: `str` - 変換済みMarkdown文字列

### 使用例

```python
from xl2md.core.converter import ExcelToMarkdownConverter

# 基本的な変換
converter = ExcelToMarkdownConverter()
result = converter.convert_file("data.xlsx", "data.md")

# 高度なクリーンアップを有効にした変換
converter = ExcelToMarkdownConverter(
    clean_whitespace=True,
    max_empty_rows=2,
    aggressive_cleanup=True,
)
result = converter.convert_string("data.xlsx")

# 空白クリーンアップを無効にした変換
converter = ExcelToMarkdownConverter(clean_whitespace=False)
result = converter.convert_file("data.xlsx", "data.md")
```

---

## PandasProcessor

pandasを使ってExcelのDataFrameを処理し、Markdownテーブルを生成するクラス。

**モジュール**: `xl2md.core.processor`

### コンストラクタ

```python
PandasProcessor(
    clean_whitespace: bool = True,
    aggressive_cleanup: bool = False,
)
```

**パラメータ**:

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `clean_whitespace` | `bool` | `True` | 空白クリーンアップを行うか |
| `aggressive_cleanup` | `bool` | `False` | 空白セル左詰め（FR-023）を有効にするか |

### メソッド

#### process_excel(excel_path) -> dict[str, str]

Excelファイルを全シート読み込み、各シートのMarkdownテーブルを返す。

```python
processor = PandasProcessor()
tables = processor.process_excel("input.xlsx")
# {"Sheet1": "| col1 | col2 |\n|...", "Sheet2": "..."}
```

**戻り値**: `dict[str, str]` - `{シート名: Markdownテーブル文字列}` の辞書

#### clean_dataframe(df) -> tuple[DataFrame, dict]

DataFrameの空白クリーンアップを行う（空行・空列削除、左詰め）。

**戻り値**: `(クリーンアップ済みDataFrame, {"empty_rows": int, "empty_cols": int})`

#### left_justify_rows(df) -> DataFrame

各行で空白セル以外の値を左側に詰める (FR-023)。

```python
import pandas as pd
processor = PandasProcessor(aggressive_cleanup=True)
df = pd.DataFrame({"A": ["", "値1"], "B": ["値2", ""]})
result = processor.left_justify_rows(df)
```

---

## WhitespaceCleaner

Markdownテキストの空白クリーンアップを行うクラス。

**モジュール**: `xl2md.core.cleaner`

### コンストラクタ

```python
WhitespaceCleaner(
    max_empty_rows: int = 1,
    remove_trailing_spaces: bool = True,
    normalize_spaces: bool = True,
)
```

**パラメータ**:

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `max_empty_rows` | `int` | `1` | 許容する最大連続空行数 |
| `remove_trailing_spaces` | `bool` | `True` | 行末空白を削除するか |
| `normalize_spaces` | `bool` | `True` | 複数スペースを正規化するか |

### インスタンスメソッド

#### clean(text) -> str

Markdownテキストをクリーンアップする。

```python
cleaner = WhitespaceCleaner(max_empty_rows=1)
result = cleaner.clean("行1\n\n\n行2")
# → "行1\n\n行2\n"
```

#### escape_table_cell(cell_value) -> str

Markdownテーブルセル内の特殊文字（`|`）をエスケープする (FR-009)。

```python
cleaner = WhitespaceCleaner()
result = cleaner.escape_table_cell("A|B")
# → "A\\|B"
```

### 静的メソッド（結合セル処理: FR-022）

#### WhitespaceCleaner.get_merged_cells_info(excel_path) -> dict[str, list[str]]

openpyxlを使ってExcelファイルの各シートの結合セル情報を取得する。

```python
merged_info = WhitespaceCleaner.get_merged_cells_info("input.xlsx")
# {"Sheet1": ["A1:B1", "C3:D5"], "Sheet2": []}
```

#### WhitespaceCleaner.count_merged_cells_processed(excel_path) -> int

Excelファイルに含まれる結合セル範囲の総数を返す（統計用）。

```python
count = WhitespaceCleaner.count_merged_cells_processed("input.xlsx")
# → 3
```

#### WhitespaceCleaner.process_worksheet(sheet) -> list[list]

openpyxlワークシートの結合セルを処理し、値のあるセルのみ保持した2次元リストを返す。

```python
import openpyxl
wb = openpyxl.load_workbook("input.xlsx")
ws = wb.active
data = WhitespaceCleaner.process_worksheet(ws)
# 結合セルの非主セルは空文字列になる
```

---

## 例外階層

**モジュール**: `xl2md.core.exceptions`

```
XL2MDError（基底例外）
├── FileNotFoundError（ファイルが見つからない）
├── InvalidExcelFileError（無効なExcel形式）
├── FileSizeExceededError（ファイルサイズ超過）
├── ProtectedFileError（保護されたファイル）
└── ConversionError（変換エラー）
```

### 使用例

```python
from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import XL2MDError, FileSizeExceededError

try:
    converter = ExcelToMarkdownConverter()
    result = converter.convert_file("input.xlsx", "output.md")
except FileSizeExceededError as e:
    print(f"ファイルサイズエラー: {e}")
except XL2MDError as e:
    print(f"変換エラー: {e}")
```
