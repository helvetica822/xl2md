"""
コントラクトテスト: ExcelToMarkdownConverter の公開APIテスト (T024)
"""

import os
import tempfile
from pathlib import Path

import pytest

# コントラクト: このインポートが成功しなければならない
from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import (
    ConversionError,
    FileSizeExceededError,
    InvalidExcelFileError,
    ProtectedFileError,
    XL2MDError,
)

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"
MULTI_SHEET_XLSX = FIXTURES_DIR / "multi_sheet.xlsx"


class TestExcelToMarkdownConverterContract:
    """ExcelToMarkdownConverterの公開APIコントラクト"""

    def test_インスタンス化できる(self) -> None:
        """デフォルト引数でインスタンス化できること"""
        converter = ExcelToMarkdownConverter()
        assert converter is not None

    def test_clean_whitespaceオプションを指定できる(self) -> None:
        """clean_whitespace=Falseでインスタンス化できること"""
        converter = ExcelToMarkdownConverter(clean_whitespace=False)
        assert converter is not None

    def test_max_empty_rowsオプションを指定できる(self) -> None:
        """max_empty_rows=2でインスタンス化できること"""
        converter = ExcelToMarkdownConverter(max_empty_rows=2)
        assert converter is not None

    def test_convert_fileメソッドが存在する(self) -> None:
        """convert_file()メソッドが公開APIに存在すること"""
        converter = ExcelToMarkdownConverter()
        assert callable(getattr(converter, "convert_file", None))

    def test_convert_fileはMarkdown文字列を返す(self) -> None:
        """convert_file()は文字列を返すこと"""
        converter = ExcelToMarkdownConverter()
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = converter.convert_file(str(SIMPLE_XLSX), output_path)
            assert isinstance(result, str)
        finally:
            os.unlink(output_path)

    def test_convert_fileは出力ファイルを作成する(self) -> None:
        """convert_file()は指定したパスにファイルを作成すること"""
        converter = ExcelToMarkdownConverter()
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            converter.convert_file(str(SIMPLE_XLSX), output_path)
            assert Path(output_path).exists()
            assert Path(output_path).stat().st_size > 0
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_convert_fileの戻り値にテーブルが含まれる(self) -> None:
        """convert_file()の結果にMarkdownテーブル記法が含まれること"""
        converter = ExcelToMarkdownConverter()
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = converter.convert_file(str(SIMPLE_XLSX), output_path)
            assert "|" in result, "Markdownテーブルの区切り文字が含まれていない"
        finally:
            os.unlink(output_path)

    def test_存在しないファイルはXL2MDErrorを送出する(self) -> None:
        """存在しないファイルを指定するとXL2MDErrorが送出されること"""
        converter = ExcelToMarkdownConverter()
        with pytest.raises(XL2MDError):
            converter.convert_file("/存在しない/ファイル.xlsx", "/tmp/out.md")

    def test_convert_stringメソッドが存在する(self) -> None:
        """convert_string()メソッドが公開APIに存在すること"""
        converter = ExcelToMarkdownConverter()
        assert callable(getattr(converter, "convert_string", None))

    def test_convert_stringはMarkdown文字列を返す(self) -> None:
        """convert_string()はMarkdown文字列を返すこと"""
        converter = ExcelToMarkdownConverter()
        result = converter.convert_string(str(SIMPLE_XLSX))
        assert isinstance(result, str)
        assert "|" in result
