"""
データモデル定義 (T031)
data-model.md の定義に基づく dataclasses
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class CellDataType(Enum):
    """セルのデータ型"""

    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    BOOLEAN = "boolean"
    FORMULA = "formula"
    EMPTY = "empty"
    ERROR = "error"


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


class JobStatus(Enum):
    """変換ジョブのステータス"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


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
        return (
            self.data_type == CellDataType.EMPTY
            or self.value is None
            or (isinstance(self.value, str) and self.value.strip() == "")
        )

    def to_string(self) -> str:
        """セル値を文字列に変換"""
        if self.is_empty():
            return ""
        if self.data_type == CellDataType.DATE:
            return self.value.isoformat() if self.value else ""
        return str(self.value)

    def has_markdown_special_chars(self) -> bool:
        """Markdownの特殊文字を含むかチェック"""
        special_chars = ["|", "*", "_", "[", "]", "`", "#"]
        value_str = self.to_string()
        return any(char in value_str for char in special_chars)


@dataclass
class Worksheet:
    """Excelファイル内の個別シートを表現"""

    name: str
    index: int
    max_row: int
    max_col: int
    cells: list[list[Cell]]
    has_data: bool = True

    def get_cell(self, row: int, col: int) -> Cell:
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
        return all(row[col].is_empty() for row in self.cells if col < len(row))


@dataclass
class ExcelFile:
    """Excelファイルの入力を表現するエンティティ"""

    path: str
    size: int
    format: str
    sheet_count: int
    sheets: list[Worksheet]
    is_protected: bool = False
    created_date: datetime | None = None


@dataclass
class MarkdownSection:
    """Markdownドキュメントのセクション（シートに対応）"""

    title: str
    content: str
    level: int = 2

    def to_markdown(self) -> str:
        """セクションをMarkdown文字列に変換"""
        heading = "#" * self.level
        return f"{heading} {self.title}\n\n{self.content}\n"


@dataclass
class MarkdownDocument:
    """出力Markdownファイルを表現"""

    path: str
    sections: list[MarkdownSection] = field(default_factory=list)
    metadata: dict[str, Any] | None = None
    size: int = 0

    def add_section(self, title: str, content: str) -> None:
        """セクションを追加"""
        self.sections.append(MarkdownSection(title, content))

    def to_string(self) -> str:
        """ドキュメント全体をMarkdown文字列に変換"""
        parts = []
        if self.metadata:
            parts.append(self._format_metadata())
        for section in self.sections:
            parts.append(section.to_markdown())
        return "\n".join(parts)

    def write(self) -> None:
        """ファイルに書き込み"""
        content = self.to_string()
        Path(self.path).write_text(content, encoding="utf-8")
        self.size = len(content.encode("utf-8"))

    def _format_metadata(self) -> str:
        """メタデータをMarkdown形式でフォーマット"""
        lines = ["---"]
        if self.metadata:
            for key, value in self.metadata.items():
                lines.append(f"{key}: {value}")
        lines.append("---\n")
        return "\n".join(lines)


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
    def create(cls, excel_path: str) -> ConversionPipeline:
        """新しいパイプラインを作成"""
        return cls(
            markitdown_stage=PipelineStage(
                type=PipelineStageType.MARKITDOWN,
                status=PipelineStageStatus.PENDING,
                input_data=excel_path,
            ),
            pandas_stage=PipelineStage(
                type=PipelineStageType.PANDAS,
                status=PipelineStageStatus.PENDING,
                input_data=None,
            ),
        )


@dataclass
class ConversionStats:
    """変換統計情報"""

    sheets_processed: int = 0
    rows_processed: int = 0
    cells_processed: int = 0
    empty_rows_removed: int = 0
    empty_cols_removed: int = 0
    merged_cells_processed: int = 0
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
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    statistics: ConversionStats = field(default_factory=ConversionStats)

    @classmethod
    def create(cls, input_path: str, output_path: str) -> ConversionJob:
        """新しい変換ジョブを作成"""
        from pathlib import Path

        file_path = Path(input_path)
        excel_file = ExcelFile(
            path=str(file_path.absolute()),
            size=file_path.stat().st_size,
            format=file_path.suffix,
            sheet_count=0,
            sheets=[],
        )
        pipeline = ConversionPipeline.create(input_path)
        markdown_doc = MarkdownDocument(path=output_path, sections=[])

        return cls(
            id=str(uuid.uuid4()),
            input_file=excel_file,
            pipeline=pipeline,
            output_file=markdown_doc,
            status=JobStatus.PENDING,
            start_time=datetime.now(),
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

    def to_dict(self) -> dict[str, Any]:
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
                "processing_time_ms": self.statistics.processing_time_ms,
            },
        }
