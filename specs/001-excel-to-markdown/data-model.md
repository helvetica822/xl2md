# データモデル: Excel to Markdown コンバーター

**日付**: 2026-02-17
**ブランチ**: 001-excel-to-markdown
**ステータス**: Phase 1完了

## 概要

このドキュメントは、Excel to Markdownコンバーターで使用されるデータエンティティとその関係を定義します。

## エンティティ図

```
┌─────────────────┐
│  ExcelFile      │
│  - path         │
│  - size         │
│  - sheets[]     │
└────────┬────────┘
         │ 1:N
         ▼
┌─────────────────┐
│  Worksheet      │
│  - name         │
│  - index        │
│  - rows[]       │
│  - cols[]       │
└────────┬────────┘
         │ 1:N
         ▼
┌─────────────────┐
│  Cell           │
│  - row          │
│  - col          │
│  - value        │
│  - data_type    │
└─────────────────┘

┌─────────────────────┐
│ ConversionPipeline  │
│  - markitdown_stage │
│  - pandas_stage     │
│  - status           │
└─────────────────────┘

┌─────────────────┐
│ ConversionJob   │
│  - input_file   │◄──── ExcelFile
│  - pipeline     │◄──── ConversionPipeline
│  - output_file  │◄──── MarkdownDocument
│  - status       │
│  - errors[]     │
└─────────────────┘

┌──────────────────┐
│ MarkdownDocument │
│  - path          │
│  - sections[]    │
│  - metadata      │
└──────────────────┘
```

## 1. ExcelFile（Excelファイル）

Excelファイルの入力を表現するエンティティ。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `path` | `str` | ファイルパス | 必須、存在確認 |
| `size` | `int` | ファイルサイズ（バイト） | ≤ 50MB |
| `format` | `str` | ファイル形式 | ".xlsx"のみ |
| `sheet_count` | `int` | シート数 | ≥ 1 |
| `sheets` | `List[Worksheet]` | ワークシートのリスト | 必須 |
| `is_protected` | `bool` | パスワード保護の有無 | Trueの場合エラー |
| `created_date` | `datetime` | ファイル作成日時 | オプション |

### Python実装

```python
from dataclasses import dataclass
from pathlib import Path
from typing import List
from datetime import datetime

@dataclass
class ExcelFile:
    """Excelファイルの入力を表現するエンティティ"""

    path: str
    size: int
    format: str
    sheet_count: int
    sheets: List['Worksheet']
    is_protected: bool = False
    created_date: datetime | None = None

    @classmethod
    def from_path(cls, path: str) -> 'ExcelFile':
        """ファイルパスからExcelFileインスタンスを生成"""
        file_path = Path(path)

        if not file_path.exists():
            raise FileNotFoundError(f"ファイルが見つかりません: {path}")

        size = file_path.stat().st_size
        if size > 50 * 1024 * 1024:  # 50MB
            raise FileSizeExceededError(
                f"ファイルサイズが上限を超えています: {size / 1024 / 1024:.1f}MB"
            )

        # openpyxlでファイルをロード
        # ... （実装詳細）

        return cls(
            path=str(file_path.absolute()),
            size=size,
            format=file_path.suffix,
            sheet_count=len(sheets),
            sheets=sheets
        )

    def validate(self) -> None:
        """ファイルの検証ルールをチェック"""
        if self.is_protected:
            raise ProtectedFileError(
                "パスワード保護されたファイルはサポートされていません"
            )

        if self.format != '.xlsx':
            raise InvalidExcelFileError(
                f"サポートされていない形式です: {self.format}"
            )
```

## 2. Worksheet（ワークシート）

Excelファイル内の個別シートを表現するエンティティ。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `name` | `str` | シート名 | 必須 |
| `index` | `int` | シートのインデックス | ≥ 0 |
| `max_row` | `int` | 最大行数 | ≥ 0 |
| `max_col` | `int` | 最大列数 | ≥ 0 |
| `cells` | `List[List[Cell]]` | セルの2次元配列 | 必須 |
| `has_data` | `bool` | データの有無 | - |

### Python実装

```python
@dataclass
class Worksheet:
    """Excelファイル内の個別シートを表現"""

    name: str
    index: int
    max_row: int
    max_col: int
    cells: List[List['Cell']]
    has_data: bool = True

    def get_cell(self, row: int, col: int) -> 'Cell':
        """特定の行・列のセルを取得"""
        if row < 0 or row >= self.max_row:
            raise IndexError(f"行インデックスが範囲外です: {row}")
        if col < 0 or col >= self.max_col:
            raise IndexError(f"列インデックスが範囲外です: {col}")

        return self.cells[row][col]

    def is_empty_row(self, row: int) -> bool:
        """指定行が空行かどうかをチェック"""
        return all(cell.is_empty() for cell in self.cells[row])

    def is_empty_col(self, col: int) -> bool:
        """指定列が空列かどうかをチェック"""
        return all(
            row[col].is_empty() for row in self.cells if col < len(row)
        )

    def count_consecutive_empty_rows(self) -> int:
        """連続する空行の最大数をカウント"""
        max_consecutive = 0
        current_consecutive = 0

        for row_idx in range(self.max_row):
            if self.is_empty_row(row_idx):
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0

        return max_consecutive
```

## 3. Cell（セル）

ワークシート内の個別セルを表現するエンティティ。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `row` | `int` | 行位置（0-indexed） | ≥ 0 |
| `col` | `int` | 列位置（0-indexed） | ≥ 0 |
| `value` | `Any` | セルの値 | - |
| `data_type` | `CellDataType` | データ型 | Enum |
| `is_merged` | `bool` | 結合セルかどうか | - |
| `formula` | `str \| None` | 数式（ある場合） | オプション |

### データ型Enum

```python
from enum import Enum

class CellDataType(Enum):
    """セルのデータ型"""
    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    BOOLEAN = "boolean"
    FORMULA = "formula"
    EMPTY = "empty"
    ERROR = "error"
```

### Python実装

```python
@dataclass
class Cell:
    """ワークシート内の個別セルを表現"""

    row: int
    col: int
    value: Any
    data_type: CellDataType
    is_merged: bool = False
    formula: str | None = None

    def is_empty(self) -> bool:
        """セルが空かどうかをチェック"""
        return self.data_type == CellDataType.EMPTY or \
               self.value is None or \
               (isinstance(self.value, str) and self.value.strip() == "")

    def to_string(self) -> str:
        """セル値を文字列に変換"""
        if self.is_empty():
            return ""

        if self.data_type == CellDataType.DATE:
            # 日付型の場合はISO形式で返す
            return self.value.isoformat() if self.value else ""

        return str(self.value)

    def has_markdown_special_chars(self) -> bool:
        """Markdownの特殊文字を含むかチェック"""
        special_chars = ['|', '*', '_', '[', ']', '`', '#']
        value_str = self.to_string()
        return any(char in value_str for char in special_chars)
```

## 4. MarkdownDocument（Markdownドキュメント）

出力Markdownファイルを表現するエンティティ。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `path` | `str` | 出力ファイルパス | 必須 |
| `sections` | `List[MarkdownSection]` | セクション（シートごと） | ≥ 1 |
| `metadata` | `dict` | メタデータ | オプション |
| `size` | `int` | ファイルサイズ（バイト） | ≥ 0 |

### Python実装

```python
@dataclass
class MarkdownSection:
    """Markdownドキュメントのセクション（シートに対応）"""
    title: str
    content: str
    level: int = 2  # 見出しレベル（## がレベル2）

    def to_markdown(self) -> str:
        """セクションをMarkdown文字列に変換"""
        heading = '#' * self.level
        return f"{heading} {self.title}\n\n{self.content}\n"


@dataclass
class MarkdownDocument:
    """出力Markdownファイルを表現"""

    path: str
    sections: List[MarkdownSection]
    metadata: dict | None = None
    size: int = 0

    def add_section(self, title: str, content: str) -> None:
        """セクションを追加"""
        self.sections.append(MarkdownSection(title, content))

    def to_string(self) -> str:
        """ドキュメント全体をMarkdown文字列に変換"""
        parts = []

        # メタデータを追加（ある場合）
        if self.metadata:
            parts.append(self._format_metadata())

        # すべてのセクションを追加
        for section in self.sections:
            parts.append(section.to_markdown())

        return "\n".join(parts)

    def write(self) -> None:
        """ファイルに書き込み"""
        content = self.to_string()
        Path(self.path).write_text(content, encoding='utf-8')
        self.size = len(content.encode('utf-8'))

    def _format_metadata(self) -> str:
        """メタデータをMarkdown形式でフォーマット"""
        lines = ["---"]
        for key, value in self.metadata.items():
            lines.append(f"{key}: {value}")
        lines.append("---\n")
        return "\n".join(lines)
```

## 5. ConversionPipeline（変換パイプライン）

Markitdown変換とpandas後処理の2段階パイプラインを表現するエンティティ。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `markitdown_stage` | `PipelineStage` | Markitdown変換段階 | 必須 |
| `pandas_stage` | `PipelineStage` | pandas加工段階 | 必須 |
| `status` | `PipelineStatus` | パイプライン全体のステータス | Enum |

### ステージEnum

```python
class PipelineStageType(Enum):
    """パイプラインステージのタイプ"""
    MARKITDOWN = "markitdown"
    PANDAS = "pandas"


class PipelineStageStatus(Enum):
    """パイプラインステージのステータス"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
```

### Python実装

```python
@dataclass
class PipelineStage:
    """パイプラインの個別ステージ"""
    type: PipelineStageType
    status: PipelineStageStatus
    input_data: Any
    output_data: Any | None = None
    error: str | None = None
    processing_time_ms: float = 0.0


@dataclass
class ConversionPipeline:
    """Markitdown + pandasの2段階パイプライン"""

    markitdown_stage: PipelineStage
    pandas_stage: PipelineStage
    status: PipelineStageStatus = PipelineStageStatus.PENDING

    @classmethod
    def create(cls, excel_path: str) -> 'ConversionPipeline':
        """新しいパイプラインを作成"""
        return cls(
            markitdown_stage=PipelineStage(
                type=PipelineStageType.MARKITDOWN,
                status=PipelineStageStatus.PENDING,
                input_data=excel_path
            ),
            pandas_stage=PipelineStage(
                type=PipelineStageType.PANDAS,
                status=PipelineStageStatus.PENDING,
                input_data=None  # markitdownステージの出力を使用
            )
        )

    def execute(self) -> str:
        """パイプラインを実行してMarkdown文字列を返す"""
        import time
        from markitdown import MarkItDown
        import pandas as pd

        # Stage 1: Markitdown変換
        self.markitdown_stage.status = PipelineStageStatus.PROCESSING
        start_time = time.time()

        try:
            md = MarkItDown()
            result = md.convert(self.markitdown_stage.input_data)
            self.markitdown_stage.output_data = result.text_content
            self.markitdown_stage.status = PipelineStageStatus.COMPLETED
            self.markitdown_stage.processing_time_ms = (time.time() - start_time) * 1000
        except Exception as e:
            self.markitdown_stage.status = PipelineStageStatus.FAILED
            self.markitdown_stage.error = str(e)
            raise

        # Stage 2: pandas後処理
        self.pandas_stage.status = PipelineStageStatus.PROCESSING
        self.pandas_stage.input_data = self.markitdown_stage.input_data
        start_time = time.time()

        try:
            # Excelファイルをpandasで読み込み直す
            df = pd.read_excel(self.markitdown_stage.input_data, sheet_name=0)

            # 空白クリーンアップ
            df = df.dropna(how='all')  # 空行削除
            df = df.dropna(axis=1, how='all')  # 空列削除

            # Markdownテーブル生成
            self.pandas_stage.output_data = df.to_markdown(index=False)
            self.pandas_stage.status = PipelineStageStatus.COMPLETED
            self.pandas_stage.processing_time_ms = (time.time() - start_time) * 1000
        except Exception as e:
            self.pandas_stage.status = PipelineStageStatus.FAILED
            self.pandas_stage.error = str(e)
            raise

        self.status = PipelineStageStatus.COMPLETED
        return self.pandas_stage.output_data
```

## 6. ConversionJob（変換ジョブ）

Excel→Markdown変換プロセスの状態を管理するエンティティ。パイプライン処理を統括する。

### 属性

| 属性名 | 型 | 説明 | 検証ルール |
|--------|---|------|-----------|
| `id` | `str` | ジョブID（UUID） | 一意 |
| `input_file` | `ExcelFile` | 入力ファイル | 必須 |
| `pipeline` | `ConversionPipeline` | 変換パイプライン | 必須 |
| `output_file` | `MarkdownDocument` | 出力ファイル | 必須 |
| `status` | `JobStatus` | 変換ステータス | Enum |
| `start_time` | `datetime` | 開始時刻 | 自動設定 |
| `end_time` | `datetime \| None` | 終了時刻 | オプション |
| `errors` | `List[str]` | エラーメッセージ | - |
| `warnings` | `List[str]` | 警告メッセージ | - |
| `statistics` | `ConversionStats` | 変換統計 | - |

### ステータスEnum

```python
class JobStatus(Enum):
    """変換ジョブのステータス"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
```

### Python実装

```python
import uuid
from datetime import datetime

@dataclass
class ConversionStats:
    """変換統計情報"""
    sheets_processed: int = 0
    rows_processed: int = 0
    cells_processed: int = 0
    empty_rows_removed: int = 0
    empty_cols_removed: int = 0
    processing_time_ms: float = 0.0


@dataclass
class ConversionJob:
    """Excel→Markdown変換プロセスの状態管理"""

    id: str
    input_file: ExcelFile
    pipeline: ConversionPipeline
    output_file: MarkdownDocument
    status: JobStatus
    start_time: datetime
    end_time: datetime | None = None
    errors: List[str] = None
    warnings: List[str] = None
    statistics: ConversionStats = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []
        if self.statistics is None:
            self.statistics = ConversionStats()

    @classmethod
    def create(cls, input_path: str, output_path: str) -> 'ConversionJob':
        """新しい変換ジョブを作成"""
        excel_file = ExcelFile.from_path(input_path)
        pipeline = ConversionPipeline.create(input_path)
        markdown_doc = MarkdownDocument(path=output_path, sections=[])

        return cls(
            id=str(uuid.uuid4()),
            input_file=excel_file,
            pipeline=pipeline,
            output_file=markdown_doc,
            status=JobStatus.PENDING,
            start_time=datetime.now()
        )

    def start(self) -> None:
        """ジョブを開始"""
        self.status = JobStatus.PROCESSING
        self.start_time = datetime.now()

    def complete(self) -> None:
        """ジョブを完了"""
        self.status = JobStatus.COMPLETED
        self.end_time = datetime.now()
        self.statistics.processing_time_ms = (
            (self.end_time - self.start_time).total_seconds() * 1000
        )

    def fail(self, error_message: str) -> None:
        """ジョブを失敗させる"""
        self.status = JobStatus.FAILED
        self.end_time = datetime.now()
        self.errors.append(error_message)

    def add_warning(self, warning: str) -> None:
        """警告を追加"""
        self.warnings.append(warning)

    def to_dict(self) -> dict:
        """ジョブ情報を辞書形式で返す（JSON出力用）"""
        return {
            "id": self.id,
            "status": self.status.value,
            "input_file": self.input_file.path,
            "output_file": self.output_file.path,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "errors": self.errors,
            "warnings": self.warnings,
            "statistics": {
                "sheets_processed": self.statistics.sheets_processed,
                "rows_processed": self.statistics.rows_processed,
                "cells_processed": self.statistics.cells_processed,
                "empty_rows_removed": self.statistics.empty_rows_removed,
                "empty_cols_removed": self.statistics.empty_cols_removed,
                "processing_time_ms": self.statistics.processing_time_ms
            }
        }
```

## エンティティ間の関係

```
ExcelFile (1) ───────────► (N) Worksheet
Worksheet (1) ───────────► (N) Cell
ConversionJob (1) ───────► (1) ExcelFile
ConversionJob (1) ───────► (1) ConversionPipeline
ConversionJob (1) ───────► (1) MarkdownDocument
ConversionPipeline (1) ──► (2) PipelineStage (Markitdown, pandas)
MarkdownDocument (1) ────► (N) MarkdownSection
```

## 検証ルールのまとめ

| エンティティ | 検証項目 | ルール |
|-------------|---------|--------|
| ExcelFile | サイズ | ≤ 50MB |
| ExcelFile | 形式 | .xlsx のみ |
| ExcelFile | 保護 | 保護されている場合エラー |
| Cell | 値 | Markdown特殊文字をエスケープ |
| Worksheet | 空行 | 2行以上連続する場合は削除 |
| Worksheet | 空列 | 末尾の空列は削除 |

## 状態遷移図

```
ConversionJob状態遷移:

    [PENDING]
        │
        │ start()
        ▼
   [PROCESSING]
        │
        ├─► complete() ──► [COMPLETED]
        │
        └─► fail() ─────► [FAILED]
```

## 7. フロントエンド型定義（TypeScript）

Svelte + TypeScript フロントエンドで使用するAPIクライアントの型定義。

### APIレスポンス型

```typescript
// frontend/src/lib/types.ts

/** エラーコード（バックエンドの ErrorResponse.code と一致）*/
export type ErrorCode =
  | 'NO_FILE_SELECTED'
  | 'EMPTY_FILENAME'
  | 'INVALID_FORMAT'
  | 'FILE_TOO_LARGE'
  | 'PROTECTED_FILE'
  | 'CONVERSION_ERROR'
  | 'INTERNAL_ERROR';

/** エラーレスポンス（/api/convert の失敗時）*/
export interface APIError {
  error: string;       // エラーメッセージ（日本語）
  code: ErrorCode;     // エラーコード
  details?: {
    filename?: string;
    size_mb?: number;
    limit_mb?: number;
    message?: string;
  };
}

/** ヘルスチェックレスポンス（/health）*/
export interface HealthCheckResponse {
  status: 'ok' | 'degraded' | 'error';
  service: string;
  version: string;
}

/** アップロード状態（UIの状態管理）*/
export type UploadState =
  | { status: 'idle' }
  | { status: 'uploading'; progress: number }
  | { status: 'converting' }
  | { status: 'completed'; filename: string; blob: Blob }
  | { status: 'error'; error: APIError };
```

### APIクライアント

```typescript
// frontend/src/lib/api.ts

import type { APIError, UploadState } from './types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

/**
 * ExcelファイルをFlaskバックエンドに送信して変換する
 * @param file アップロードするExcelファイル
 * @param onProgress アップロード進捗コールバック（0-100）
 * @returns 変換済みMarkdownファイルのBlob
 */
export function convertExcel(
  file: File,
  onProgress: (percent: number) => void
): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();

    // アップロード進捗を追跡（fetch APIは進捗非対応のためXHRを使用）
    xhr.upload.addEventListener('progress', (e) => {
      if (e.lengthComputable) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    });

    xhr.addEventListener('load', () => {
      if (xhr.status === 200) {
        resolve(xhr.response as Blob);
      } else {
        try {
          const err = JSON.parse(xhr.responseText) as APIError;
          reject(err);
        } catch {
          reject({
            error: '予期しないエラーが発生しました',
            code: 'INTERNAL_ERROR'
          } satisfies APIError);
        }
      }
    });

    xhr.addEventListener('error', () => {
      reject({
        error: 'ネットワークエラーが発生しました',
        code: 'INTERNAL_ERROR'
      } satisfies APIError);
    });

    const formData = new FormData();
    formData.append('file', file);
    xhr.open('POST', `${API_BASE}/convert`);
    xhr.responseType = 'blob';
    // Content-Type ヘッダーは設定しない（ブラウザが自動でboundaryを設定する）
    xhr.send(formData);
  });
}

/**
 * 変換済みMarkdownをファイルとしてダウンロードする
 * @param blob Markdownファイルのデータ
 * @param filename ダウンロードファイル名
 */
export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}
```

## 次のステップ

Phase 1の成果物（完了）:
- ✅ `contracts/api.yaml` - OpenAPI仕様
- ✅ `quickstart.md` - クイックスタートガイド
- ✅ TypeScript 型定義（フロントエンド）

次のコマンド: `/speckit.tasks` でタスク分解へ進む
