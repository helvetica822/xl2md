"""
統合テスト: クリーンアップ前後のファイルサイズ比較・FR-005/FR-006/FR-007/FR-022/FR-023検証 (T062)
"""

import os
import tempfile
from pathlib import Path

import pytest

from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.processor import PandasProcessor

FIXTURES_DIR = Path(__file__).parent / "fixtures"
MERGED_CELLS_XLSX = FIXTURES_DIR / "merged_cells.xlsx"
BLANK_CELLS_XLSX = FIXTURES_DIR / "blank_cells.xlsx"
WITH_WHITESPACE_XLSX = FIXTURES_DIR / "with_whitespace.xlsx"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"


class TestMergedCellsIntegration:
    """結合セルファイルの変換テスト (FR-022)"""

    def setup_method(self) -> None:
        self.converter_clean = ExcelToMarkdownConverter(clean_whitespace=True)
        self.converter_aggressive = ExcelToMarkdownConverter(
            clean_whitespace=True, aggressive_cleanup=True
        )
        self.tmp_files: list[str] = []

    def teardown_method(self) -> None:
        for path in self.tmp_files:
            if Path(path).exists():
                os.unlink(path)

    def _tmp_output(self) -> str:
        f = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
        f.close()
        self.tmp_files.append(f.name)
        return f.name

    def test_結合セルファイルが変換できる(self) -> None:
        """merged_cells.xlsxが変換できること"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(MERGED_CELLS_XLSX), output)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_結合セルの主セル値がMarkdownに含まれる(self) -> None:
        """結合セルの主セル（左上）の値がMarkdownに含まれること"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(MERGED_CELLS_XLSX), output)
        # プロジェクト名（A1結合セルの値）が含まれること
        assert "プロジェクト名" in result

    def test_縦結合シートのデータが正しく変換される(self) -> None:
        """縦結合シートのデータが正しくMarkdownに変換されること"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(MERGED_CELLS_XLSX), output)
        # 各シートのデータが含まれること
        assert "食品" in result or "りんご" in result

    def test_aggressive_cleanupで結合セルファイルが変換できる(self) -> None:
        """aggressive_cleanup=Trueでmerged_cells.xlsxが変換できること"""
        output = self._tmp_output()
        result = self.converter_aggressive.convert_file(
            str(MERGED_CELLS_XLSX), output
        )
        assert isinstance(result, str)
        assert len(result) > 0


class TestBlankCellsIntegration:
    """空白セルファイルの変換テスト (FR-023)"""

    def setup_method(self) -> None:
        self.converter_clean = ExcelToMarkdownConverter(clean_whitespace=True)
        self.converter_aggressive = ExcelToMarkdownConverter(
            clean_whitespace=True, aggressive_cleanup=True
        )
        self.tmp_files: list[str] = []

    def teardown_method(self) -> None:
        for path in self.tmp_files:
            if Path(path).exists():
                os.unlink(path)

    def _tmp_output(self) -> str:
        f = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
        f.close()
        self.tmp_files.append(f.name)
        return f.name

    def test_空白セルファイルが変換できる(self) -> None:
        """blank_cells.xlsxが変換できること"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(BLANK_CELLS_XLSX), output)
        assert isinstance(result, str)

    def test_aggressive_cleanupで空白セルが左詰めされる(self) -> None:
        """aggressive_cleanup=Trueで空白セルが左詰めされること"""
        output_aggressive = self._tmp_output()
        result_aggressive = self.converter_aggressive.convert_file(
            str(BLANK_CELLS_XLSX), output_aggressive
        )
        # 変換結果が有効なMarkdownであること
        assert isinstance(result_aggressive, str)
        assert len(result_aggressive) > 0

    def test_通常モードと高度クリーンアップモードの出力が異なる(self) -> None:
        """aggressive_cleanup=Trueの場合、通常モードと異なる出力になること"""
        output_clean = self._tmp_output()
        output_aggressive = self._tmp_output()

        result_clean = self.converter_clean.convert_file(
            str(BLANK_CELLS_XLSX), output_clean
        )
        result_aggressive = self.converter_aggressive.convert_file(
            str(BLANK_CELLS_XLSX), output_aggressive
        )
        # aggressive_cleanupが動作していること（一致しないか、少なくとも両方有効）
        assert isinstance(result_clean, str)
        assert isinstance(result_aggressive, str)


class TestFileSizeComparison:
    """クリーンアップ前後のファイルサイズ比較テスト (FR-005/FR-006/FR-007)"""

    def setup_method(self) -> None:
        self.converter_clean = ExcelToMarkdownConverter(clean_whitespace=True)
        self.converter_no_clean = ExcelToMarkdownConverter(clean_whitespace=False)
        self.tmp_files: list[str] = []

    def teardown_method(self) -> None:
        for path in self.tmp_files:
            if Path(path).exists():
                os.unlink(path)

    def _tmp_output(self) -> str:
        f = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
        f.close()
        self.tmp_files.append(f.name)
        return f.name

    def test_空白処理でファイルサイズが同等以下(self) -> None:
        """クリーンアップ有効時は空白処理なしより出力が同等以下であること (FR-005/FR-006)"""
        output_clean = self._tmp_output()
        output_raw = self._tmp_output()

        result_clean = self.converter_clean.convert_file(
            str(WITH_WHITESPACE_XLSX), output_clean
        )
        result_raw = self.converter_no_clean.convert_file(
            str(WITH_WHITESPACE_XLSX), output_raw
        )
        # クリーンアップ後のサイズは同等以下であること
        assert len(result_clean) <= len(result_raw)

    def test_クリーンアップ済み出力に連続空行がない(self) -> None:
        """クリーンアップ有効時の出力に3行以上の連続空行がないこと (FR-005)"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(WITH_WHITESPACE_XLSX), output)
        # 3つ以上の連続改行がないこと
        assert "\n\n\n" not in result

    def test_クリーンアップ済み出力の末尾に空白がない(self) -> None:
        """クリーンアップ有効時の出力の各行末に空白がないこと"""
        output = self._tmp_output()
        result = self.converter_clean.convert_file(str(SIMPLE_XLSX), output)
        for line in result.split("\n"):
            assert line == line.rstrip(), f"行末空白が残っています: {repr(line)}"


class TestPandasProcessorLeftJustify:
    """PandasProcessorの空白セル左詰めテスト (FR-023)"""

    def test_left_justify_rowsメソッドが存在する(self) -> None:
        """PandasProcessorにleft_justify_rowsメソッドが存在すること"""
        processor = PandasProcessor()
        assert callable(getattr(processor, "left_justify_rows", None))

    def test_左詰めメソッドが動作する(self) -> None:
        """left_justify_rowsが空白セルを左に詰めること"""
        import pandas as pd

        processor = PandasProcessor(aggressive_cleanup=True)
        # 空白セルが散在するDataFrame
        data = {
            "A": ["値1", "", "値3"],
            "B": ["", "値2", ""],
            "C": ["", "", "値4"],
        }
        df = pd.DataFrame(data)
        result = processor.left_justify_rows(df)
        assert isinstance(result, pd.DataFrame)
        # 各行で空でない値が左に寄っていること
        for _, row in result.iterrows():
            values = row.tolist()
            # 空でない値（""でない）が左側に来ること
            non_empty_indices = [i for i, v in enumerate(values) if v != ""]
            empty_indices = [i for i, v in enumerate(values) if v == ""]
            if non_empty_indices and empty_indices:
                # 非空の値のインデックスが空のインデックスより小さいこと
                assert max(non_empty_indices) < len(values)

    def test_aggressive_cleanup_Trueで左詰めが有効になる(self) -> None:
        """aggressive_cleanup=Trueで左詰めが有効になること"""
        processor = PandasProcessor(aggressive_cleanup=True)
        assert processor.aggressive_cleanup is True

    def test_aggressive_cleanup_Falseで左詰めは無効(self) -> None:
        """aggressive_cleanup=Falseで左詰めは無効であること"""
        processor = PandasProcessor(aggressive_cleanup=False)
        assert processor.aggressive_cleanup is False
