"""
ユニットテスト: データモデルのテスト
src/xl2md/core/models.py のカバレッジ向上
"""

from datetime import datetime

import pytest

from xl2md.core.models import (
    Cell,
    CellDataType,
    ConversionJob,
    ConversionPipeline,
    ConversionStats,
    ExcelFile,
    JobStatus,
    MarkdownDocument,
    MarkdownSection,
    PipelineStage,
    PipelineStageStatus,
    PipelineStageType,
    Worksheet,
)


class TestCellDataType:
    """CellDataType Enum のテスト"""

    def test_全Enum値が定義されている(self) -> None:
        assert CellDataType.TEXT.value == "text"
        assert CellDataType.NUMBER.value == "number"
        assert CellDataType.DATE.value == "date"
        assert CellDataType.BOOLEAN.value == "boolean"
        assert CellDataType.FORMULA.value == "formula"
        assert CellDataType.EMPTY.value == "empty"
        assert CellDataType.ERROR.value == "error"


class TestCell:
    """Cell dataclass のテスト"""

    def test_Cellが作成できる(self) -> None:
        cell = Cell(row=0, col=0, value="テスト", data_type=CellDataType.TEXT)
        assert cell.row == 0
        assert cell.col == 0
        assert cell.value == "テスト"

    def test_空セルの判定(self) -> None:
        empty_cell = Cell(row=0, col=0, value=None, data_type=CellDataType.EMPTY)
        assert empty_cell.is_empty() is True

    def test_空文字列セルの判定(self) -> None:
        cell = Cell(row=0, col=0, value="  ", data_type=CellDataType.TEXT)
        assert cell.is_empty() is True

    def test_値ありセルの判定(self) -> None:
        cell = Cell(row=0, col=0, value="データ", data_type=CellDataType.TEXT)
        assert cell.is_empty() is False

    def test_to_stringが文字列を返す(self) -> None:
        cell = Cell(row=0, col=0, value="テスト", data_type=CellDataType.TEXT)
        assert cell.to_string() == "テスト"

    def test_空セルのto_stringは空文字列(self) -> None:
        cell = Cell(row=0, col=0, value=None, data_type=CellDataType.EMPTY)
        assert cell.to_string() == ""

    def test_Markdown特殊文字の検出(self) -> None:
        cell = Cell(row=0, col=0, value="A|B", data_type=CellDataType.TEXT)
        assert cell.has_markdown_special_chars() is True

    def test_特殊文字なしセルの判定(self) -> None:
        cell = Cell(row=0, col=0, value="普通のテキスト", data_type=CellDataType.TEXT)
        assert cell.has_markdown_special_chars() is False

    def test_デフォルト値(self) -> None:
        cell = Cell(row=1, col=2, value="x", data_type=CellDataType.TEXT)
        assert cell.is_merged is False
        assert cell.formula is None


class TestWorksheet:
    """Worksheet dataclass のテスト"""

    def _make_worksheet(self) -> Worksheet:
        cells = [
            [
                Cell(row=0, col=0, value="名前", data_type=CellDataType.TEXT),
                Cell(row=0, col=1, value="年齢", data_type=CellDataType.TEXT),
            ],
            [
                Cell(row=1, col=0, value="田中", data_type=CellDataType.TEXT),
                Cell(row=1, col=1, value=None, data_type=CellDataType.EMPTY),
            ],
        ]
        return Worksheet(name="テスト", index=0, max_row=2, max_col=2, cells=cells)

    def test_ワークシートが作成できる(self) -> None:
        ws = self._make_worksheet()
        assert ws.name == "テスト"
        assert ws.max_row == 2

    def test_get_cellでセルを取得できる(self) -> None:
        ws = self._make_worksheet()
        cell = ws.get_cell(0, 0)
        assert cell.value == "名前"

    def test_範囲外のget_cellはIndexError(self) -> None:
        ws = self._make_worksheet()
        with pytest.raises(IndexError):
            ws.get_cell(99, 0)

    def test_空行の判定(self) -> None:
        ws = self._make_worksheet()
        # 行1（田中, None）はNoneがあるが全空ではない
        assert ws.is_empty_row(0) is False

    def test_空列の判定(self) -> None:
        ws = self._make_worksheet()
        assert ws.is_empty_col(0) is False


class TestMarkdownSection:
    """MarkdownSection dataclass のテスト"""

    def test_セクションが作成できる(self) -> None:
        section = MarkdownSection(title="テスト", content="| a | b |")
        assert section.title == "テスト"
        assert section.level == 2

    def test_to_markdownでMarkdown文字列を返す(self) -> None:
        section = MarkdownSection(title="シート1", content="| a | b |")
        md = section.to_markdown()
        assert "## シート1" in md
        assert "| a | b |" in md


class TestMarkdownDocument:
    """MarkdownDocument dataclass のテスト"""

    def test_ドキュメントが作成できる(self) -> None:
        doc = MarkdownDocument(path="/tmp/test.md")
        assert doc.path == "/tmp/test.md"
        assert doc.sections == []

    def test_セクションを追加できる(self) -> None:
        doc = MarkdownDocument(path="/tmp/test.md")
        doc.add_section("シート1", "| a | b |")
        assert len(doc.sections) == 1

    def test_to_stringでMarkdown文字列を返す(self) -> None:
        doc = MarkdownDocument(path="/tmp/test.md")
        doc.add_section("シート1", "| a | b |")
        result = doc.to_string()
        assert "シート1" in result

    def test_メタデータ付きto_string(self) -> None:
        doc = MarkdownDocument(
            path="/tmp/test.md",
            metadata={"source": "test.xlsx"},
        )
        doc.add_section("シート1", "| a |")
        result = doc.to_string()
        assert "---" in result
        assert "source: test.xlsx" in result


class TestConversionStats:
    """ConversionStats dataclass のテスト"""

    def test_デフォルト値が0(self) -> None:
        stats = ConversionStats()
        assert stats.sheets_processed == 0
        assert stats.rows_processed == 0
        assert stats.empty_rows_removed == 0
        assert stats.merged_cells_processed == 0
        assert stats.processing_time_ms == 0.0


class TestConversionPipeline:
    """ConversionPipeline のテスト"""

    def test_createでパイプラインを作成できる(self) -> None:
        pipeline = ConversionPipeline.create("input.xlsx")
        assert pipeline.markitdown_stage.type == PipelineStageType.MARKITDOWN
        assert pipeline.pandas_stage.type == PipelineStageType.PANDAS
        assert pipeline.status == PipelineStageStatus.PENDING


class TestConversionJob:
    """ConversionJob のテスト"""

    def _make_job(self) -> ConversionJob:
        return ConversionJob.create(
            "tests/integration/fixtures/simple.xlsx", "/tmp/output.md"
        )

    def test_createでジョブを作成できる(self) -> None:
        job = self._make_job()
        assert job.status == JobStatus.PENDING
        assert job.errors == []
        assert job.warnings == []

    def test_startでステータスが変わる(self) -> None:
        job = self._make_job()
        job.start()
        assert job.status == JobStatus.PROCESSING

    def test_completeでステータスが変わる(self) -> None:
        job = self._make_job()
        job.start()
        job.complete()
        assert job.status == JobStatus.COMPLETED
        assert job.end_time is not None

    def test_failでエラーが記録される(self) -> None:
        job = self._make_job()
        job.fail("変換エラーが発生しました")
        assert job.status == JobStatus.FAILED
        assert len(job.errors) == 1

    def test_add_warningで警告を追加できる(self) -> None:
        job = self._make_job()
        job.add_warning("警告メッセージ")
        assert len(job.warnings) == 1

    def test_to_dictで辞書を返す(self) -> None:
        job = self._make_job()
        result = job.to_dict()
        assert "id" in result
        assert "status" in result
        assert "statistics" in result
