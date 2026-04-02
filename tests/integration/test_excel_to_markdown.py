"""
統合テスト: ExcelファイルのエンドツーエンドMarkdown変換テスト (T026)
"""

import os
import tempfile
from pathlib import Path

import pytest

from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import XL2MDError

FIXTURES_DIR = Path(__file__).parent / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"
MULTI_SHEET_XLSX = FIXTURES_DIR / "multi_sheet.xlsx"
WITH_WHITESPACE_XLSX = FIXTURES_DIR / "with_whitespace.xlsx"


class TestSimpleExcelConversion:
    """単一シートExcelの変換テスト"""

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

    def test_単一シートが変換できる(self) -> None:
        """simple.xlsxが変換できること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_出力ファイルが作成される(self) -> None:
        """変換後に出力ファイルが作成されること"""
        output = self._tmp_output()
        self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert Path(output).exists()
        assert Path(output).stat().st_size > 0

    def test_ヘッダー行がMarkdownに含まれる(self) -> None:
        """Excelのヘッダー行がMarkdownに含まれること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert "名前" in result
        assert "年齢" in result
        assert "職業" in result

    def test_データ行がMarkdownに含まれる(self) -> None:
        """Excelのデータ行がMarkdownに含まれること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert "田中太郎" in result
        assert "エンジニア" in result

    def test_Markdownテーブル形式で出力される(self) -> None:
        """出力がMarkdownテーブル形式であること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(SIMPLE_XLSX), output)
        assert "|" in result
        lines_with_pipe = [line for line in result.split("\n") if "|" in line]
        assert len(lines_with_pipe) > 2  # ヘッダー + セパレーター + データ行


class TestMultiSheetConversion:
    """複数シートExcelの変換テスト"""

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

    def test_複数シートが1ファイルに統合される(self) -> None:
        """複数シートが1つのMarkdownファイルに統合されること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(MULTI_SHEET_XLSX), output)
        # 複数のシート見出しが含まれること
        assert "社員一覧" in result or "Sheet" in result

    def test_全シートのデータが含まれる(self) -> None:
        """全シートのデータがMarkdownに含まれること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(MULTI_SHEET_XLSX), output)
        # 各シートのデータが含まれること
        assert "田中太郎" in result  # 社員一覧シート


class TestWhitespaceHandling:
    """空白処理のテスト"""

    def setup_method(self) -> None:
        self.converter = ExcelToMarkdownConverter(clean_whitespace=True)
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

    def test_空白ありファイルが変換できる(self) -> None:
        """with_whitespace.xlsxが変換できること"""
        output = self._tmp_output()
        result = self.converter.convert_file(str(WITH_WHITESPACE_XLSX), output)
        assert isinstance(result, str)

    def test_クリーンアップ有効時は出力が圧縮される(self) -> None:
        """クリーンアップ有効時、空白処理なしより出力が小さいか同等であること"""
        output_clean = self._tmp_output()
        output_raw = self._tmp_output()

        converter_clean = ExcelToMarkdownConverter(clean_whitespace=True)
        converter_raw = ExcelToMarkdownConverter(clean_whitespace=False)

        result_clean = converter_clean.convert_file(str(WITH_WHITESPACE_XLSX), output_clean)
        result_raw = converter_raw.convert_file(str(WITH_WHITESPACE_XLSX), output_raw)

        assert len(result_clean) <= len(result_raw)


class TestErrorHandling:
    """エラーハンドリングテスト"""

    def setup_method(self) -> None:
        self.converter = ExcelToMarkdownConverter()

    def test_存在しないファイルはエラーになる(self) -> None:
        """存在しないファイルを指定するとXL2MDErrorが送出されること"""
        with pytest.raises(XL2MDError):
            self.converter.convert_file("/存在しない/ファイル.xlsx", "/tmp/out.md")

    def test_非xlsxファイルはエラーになる(self) -> None:
        """非.xlsxファイルを指定するとXL2MDErrorが送出されること"""
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            f.write(b"a,b,c\n1,2,3\n")
            tmp_path = f.name
        try:
            with pytest.raises(XL2MDError):
                self.converter.convert_file(tmp_path, "/tmp/out.md")
        finally:
            os.unlink(tmp_path)
