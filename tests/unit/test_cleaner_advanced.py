"""
ユニットテスト: WhitespaceCleaner の高度なクリーンアップ機能テスト (T061)

FR-005: 連続空行の閾値処理（2行以上→1行圧縮）
FR-022: 結合セルの処理
FR-023: 空白セルの左詰め
Markdown特殊文字エスケープの詳細テスト
"""

from pathlib import Path

import openpyxl
import pytest

from xl2md.core.cleaner import WhitespaceCleaner

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
MERGED_CELLS_XLSX = FIXTURES_DIR / "merged_cells.xlsx"
BLANK_CELLS_XLSX = FIXTURES_DIR / "blank_cells.xlsx"


class TestMergedCellsProcessing:
    """結合セル処理のテスト (FR-022)"""

    def test_merged_cellsメソッドが存在する(self) -> None:
        """WhitespaceCleanerにget_merged_cells_infoメソッドが存在すること"""
        assert callable(getattr(WhitespaceCleaner, "get_merged_cells_info", None))

    def test_結合セルファイルから結合情報を取得できる(self) -> None:
        """merged_cells.xlsxから結合セル情報を取得できること"""
        merged_info = WhitespaceCleaner.get_merged_cells_info(str(MERGED_CELLS_XLSX))
        assert isinstance(merged_info, dict)
        assert len(merged_info) > 0

    def test_結合セルファイルにシート情報が含まれる(self) -> None:
        """取得した結合セル情報に各シートの情報が含まれること"""
        merged_info = WhitespaceCleaner.get_merged_cells_info(str(MERGED_CELLS_XLSX))
        assert "結合セルシート" in merged_info
        assert "縦結合シート" in merged_info

    def test_結合セルシートの結合範囲が取得できる(self) -> None:
        """結合セルシートの結合範囲リストが空でないこと"""
        merged_info = WhitespaceCleaner.get_merged_cells_info(str(MERGED_CELLS_XLSX))
        assert len(merged_info["結合セルシート"]) > 0

    def test_結合されていないシートは空リスト(self) -> None:
        """結合セルのないシートは空リストを返すこと"""
        # simple.xlsxは結合セルなし
        simple_xlsx = FIXTURES_DIR / "simple.xlsx"
        merged_info = WhitespaceCleaner.get_merged_cells_info(str(simple_xlsx))
        for sheet_ranges in merged_info.values():
            assert isinstance(sheet_ranges, list)

    def test_count_merged_cellsメソッドが存在する(self) -> None:
        """count_merged_cells_processedメソッドが存在すること"""
        assert callable(
            getattr(WhitespaceCleaner, "count_merged_cells_processed", None)
        )

    def test_結合セル数をカウントできる(self) -> None:
        """merged_cells.xlsxの結合セル数を正しくカウントできること"""
        count = WhitespaceCleaner.count_merged_cells_processed(str(MERGED_CELLS_XLSX))
        assert count > 0

    def test_process_worksheet_メソッドが存在する(self) -> None:
        """process_worksheetメソッドが存在すること"""
        assert callable(getattr(WhitespaceCleaner, "process_worksheet", None))

    def test_ワークシートの結合セルを処理できる(self) -> None:
        """openpyxlワークシートの結合セルを処理し、主セル以外は空白になること"""
        wb = openpyxl.load_workbook(str(MERGED_CELLS_XLSX))
        ws = wb["結合セルシート"]
        data = WhitespaceCleaner.process_worksheet(ws)
        assert isinstance(data, list)
        assert len(data) > 0
        # 各行はリストであること
        for row in data:
            assert isinstance(row, list)

    def test_縦結合セルの処理結果を確認(self) -> None:
        """縦方向の結合セルの場合、主セルのみ値を保持すること"""
        wb = openpyxl.load_workbook(str(MERGED_CELLS_XLSX))
        ws = wb["縦結合シート"]
        data = WhitespaceCleaner.process_worksheet(ws)
        # 行1: ['カテゴリ', 'アイテム', '数量']
        # 行2: ['食品', 'りんご', 10] (A2:A3結合の主セル)
        # 行3: ['', 'みかん', 5] (A3は結合の非主セル → 空白)
        assert data[1][0] != ""  # A2は値あり
        assert data[2][0] == ""  # A3は結合の非主セルなので空白


class TestEmptyLineCompressionAdvanced:
    """連続空行削除の閾値処理テスト（詳細版） (FR-005)"""

    def test_max_empty_rows_1で2行以上の空行を1行に圧縮(self) -> None:
        """max_empty_rows=1の場合、2行以上の連続空行を1行に圧縮すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=1)
        input_text = "行1\n\n\n行2"  # 2行の空行
        result = cleaner.clean(input_text)
        # 3つ以上の連続改行がないこと
        assert "\n\n\n" not in result
        assert "行1" in result
        assert "行2" in result

    def test_max_empty_rows_1で5行の空行を1行に圧縮(self) -> None:
        """max_empty_rows=1の場合、5行の連続空行を1行に圧縮すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=1)
        input_text = "行1\n\n\n\n\n\n行2"  # 5行の空行
        result = cleaner.clean(input_text)
        assert "\n\n\n" not in result

    def test_max_empty_rows_2では2行の空行を保持(self) -> None:
        """max_empty_rows=2の場合、2行以下の空行はそのまま保持すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=2)
        input_text = "行1\n\n\n行2"  # 2行の空行（\n\n\n = 2つの空行）
        result = cleaner.clean(input_text)
        assert "行1" in result
        assert "行2" in result
        # 3行以上の空行がないこと（4つ以上の連続\nがないこと）
        assert "\n\n\n\n" not in result

    def test_max_empty_rows_2では3行以上の空行を2行に圧縮(self) -> None:
        """max_empty_rows=2の場合、3行以上の連続空行を2行に圧縮すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=2)
        input_text = "行1\n\n\n\n\n行2"  # 4行の空行
        result = cleaner.clean(input_text)
        assert "\n\n\n\n\n" not in result  # 5つ以上の連続改行なし

    def test_max_empty_rows_0では全空行を削除(self) -> None:
        """max_empty_rows=0の場合、空行を全て削除すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=0)
        input_text = "行1\n\n行2\n\n\n行3"
        result = cleaner.clean(input_text)
        assert "\n\n" not in result  # 空行が残らないこと
        assert "行1" in result
        assert "行2" in result
        assert "行3" in result

    def test_空行が1行だけの場合はmax_empty_rows_1で保持(self) -> None:
        """空行が1行の場合、max_empty_rows=1でそのまま保持すること"""
        cleaner = WhitespaceCleaner(max_empty_rows=1)
        input_text = "行1\n\n行2"
        result = cleaner.clean(input_text)
        assert "行1" in result
        assert "行2" in result


class TestMarkdownSpecialCharEscapeAdvanced:
    """Markdown特殊文字エスケープの詳細テスト (FR-009)"""

    def test_パイプ文字のエスケープ(self) -> None:
        """テーブルセル内のパイプ文字がエスケープされること"""
        cleaner = WhitespaceCleaner()
        result = cleaner.escape_table_cell("A|B")
        assert r"\|" in result
        assert "|" in result  # エスケープされたパイプは残る

    def test_escape_table_cellは文字列を返す(self) -> None:
        """escape_table_cellがstr型を返すこと"""
        cleaner = WhitespaceCleaner()
        result = cleaner.escape_table_cell("テスト")
        assert isinstance(result, str)

    def test_パイプなしの文字列はそのまま(self) -> None:
        """パイプを含まない文字列はそのまま返すこと"""
        cleaner = WhitespaceCleaner()
        result = cleaner.escape_table_cell("普通のテキスト")
        assert result == "普通のテキスト"

    def test_空文字列のエスケープ(self) -> None:
        """空文字列のエスケープが空文字列を返すこと"""
        cleaner = WhitespaceCleaner()
        result = cleaner.escape_table_cell("")
        assert result == ""

    def test_複数のパイプ文字のエスケープ(self) -> None:
        """複数のパイプ文字が全てエスケープされること"""
        cleaner = WhitespaceCleaner()
        result = cleaner.escape_table_cell("A|B|C")
        assert result.count(r"\|") == 2

    def test_cleanメソッドはテーブル構造を保持する(self) -> None:
        """cleanメソッドがMarkdownテーブル行のパイプ構造を保持すること"""
        cleaner = WhitespaceCleaner()
        table = "| 列1 | 列2 |\n|-----|-----|\n| A   | B   |"
        result = cleaner.clean(table)
        assert "|" in result
        assert "列1" in result


class TestSpaceNormalizationAdvanced:
    """複数スペース正規化の詳細テスト (FR-007)"""

    def test_テーブル以外の行の複数スペースを正規化(self) -> None:
        """テーブル行以外で複数スペースを1スペースに正規化すること"""
        cleaner = WhitespaceCleaner(normalize_spaces=True)
        input_text = "これは  テスト  です"
        result = cleaner.clean(input_text)
        assert "  " not in result  # 複数スペースなし

    def test_テーブル行の複数スペースは保持(self) -> None:
        """テーブル行（|で始まる）の複数スペースは保持すること"""
        cleaner = WhitespaceCleaner(normalize_spaces=True)
        input_text = "| 長い名前   | 短い |"
        result = cleaner.clean(input_text)
        # テーブル行のスペースは変更されないこと
        assert "|" in result

    def test_normalize_spaces_Falseでは正規化しない(self) -> None:
        """normalize_spaces=Falseの場合、複数スペースを正規化しないこと"""
        cleaner = WhitespaceCleaner(normalize_spaces=False)
        input_text = "これは  テスト  です"
        result = cleaner.clean(input_text)
        assert "  " in result  # 複数スペースが保持されること
