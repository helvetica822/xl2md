"""
ユニットテスト: ExcelToMarkdownConverter の変換パイプラインテスト (T028)
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import ConversionError, XL2MDError

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"
MULTI_SHEET_XLSX = FIXTURES_DIR / "multi_sheet.xlsx"


class TestConverterInitialization:
    """コンバーター初期化テスト"""

    def test_デフォルト設定でインスタンス化できる(self) -> None:
        """デフォルト設定でインスタンス化できること"""
        converter = ExcelToMarkdownConverter()
        assert converter is not None

    def test_clean_whitespace_trueがデフォルト(self) -> None:
        """clean_whitespace のデフォルト値が True であること"""
        converter = ExcelToMarkdownConverter()
        assert converter.clean_whitespace is True

    def test_max_empty_rows_1がデフォルト(self) -> None:
        """max_empty_rows のデフォルト値が 1 であること"""
        converter = ExcelToMarkdownConverter()
        assert converter.max_empty_rows == 1

    def test_カスタム設定でインスタンス化できる(self) -> None:
        """カスタム設定でインスタンス化できること"""
        converter = ExcelToMarkdownConverter(clean_whitespace=False, max_empty_rows=3)
        assert converter.clean_whitespace is False
        assert converter.max_empty_rows == 3


class TestConverterConvertFile:
    """convert_fileメソッドのテスト"""

    def setup_method(self) -> None:
        self.converter = ExcelToMarkdownConverter()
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

    def test_単一シートの変換が成功する(self) -> None:
        """単一シートのExcelファイルが正常に変換されること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_複数シートの変換が成功する(self) -> None:
        """複数シートのExcelファイルが正常に変換されること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(MULTI_SHEET_XLSX), output)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_出力ファイルの内容が戻り値と一致する(self) -> None:
        """出力ファイルの内容が戻り値のMarkdown文字列と一致すること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        file_content = Path(output).read_text(encoding="utf-8")
        assert result == file_content

    def test_存在しないファイルはXL2MDError(self) -> None:
        """存在しないファイルはXL2MDErrorが送出されること"""
        with pytest.raises(XL2MDError):
            self.converter.convert_file("/存在しない/ファイル.xlsx", "/tmp/out.md")


class TestConverterConvertString:
    """convert_stringメソッドのテスト"""

    def setup_method(self) -> None:
        self.converter = ExcelToMarkdownConverter()

    def test_Markdownの文字列を返す(self) -> None:
        """convert_string()はMarkdown文字列を返すこと"""
        result = self.converter.convert_string(str(SIMPLE_XLSX))
        assert isinstance(result, str)
        assert "|" in result

    def test_テーブルのデータが含まれる(self) -> None:
        """変換結果にExcelのデータが含まれること"""
        result = self.converter.convert_string(str(SIMPLE_XLSX))
        assert "名前" in result or "田中" in result
