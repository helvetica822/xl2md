"""
WhitespaceCleaner - Markdown出力の空白クリーンアップ (T034, T065, T067)

責務:
- Markdownテキストの空白クリーンアップ（連続空行圧縮・行末空白削除・スペース正規化）
- Markdown特殊文字のエスケープ（テーブルセル内）
- openpyxl結合セル情報の取得・処理（FR-022 サポート）
"""

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


class WhitespaceCleaner:
    """
    Markdownテキストの空白クリーンアップを行うクラス。

    - 連続空行の圧縮（FR-005）
    - 行末空白の正規化
    - Markdown特殊文字のエスケープ（テーブルセル内）（FR-009）
    """

    def __init__(
        self,
        max_empty_rows: int = 1,
        remove_trailing_spaces: bool = True,
        normalize_spaces: bool = True,
    ) -> None:
        """
        Args:
            max_empty_rows: 許容する最大連続空行数（デフォルト: 1）
            remove_trailing_spaces: 行末空白を削除するか（デフォルト: True）
            normalize_spaces: 複数スペースを正規化するか（デフォルト: True）
        """
        self.max_empty_rows = max_empty_rows
        self.remove_trailing_spaces = remove_trailing_spaces
        self.normalize_spaces = normalize_spaces

    def clean(self, text: str) -> str:
        """
        Markdownテキストをクリーンアップする。

        Args:
            text: クリーンアップ対象のMarkdownテキスト

        Returns:
            クリーンアップ済みのMarkdownテキスト
        """
        if not text:
            return text

        result = text

        if self.remove_trailing_spaces:
            result = self._remove_trailing_spaces(result)

        result = self._compress_empty_lines(result)

        if self.normalize_spaces:
            result = self._normalize_spaces(result)

        result = self._normalize_eof(result)

        logger.debug("クリーンアップ完了: 入力 %d文字 → 出力 %d文字", len(text), len(result))
        return result

    def _remove_trailing_spaces(self, text: str) -> str:
        """各行末の空白を削除する"""
        lines = text.split("\n")
        return "\n".join(line.rstrip() for line in lines)

    def _compress_empty_lines(self, text: str) -> str:
        """連続空行を max_empty_rows 行に圧縮する (FR-005)"""
        # max_empty_rows+1 行以上の連続空行を max_empty_rows 行に置換
        pattern = r"\n{" + str(self.max_empty_rows + 2) + r",}"
        replacement = "\n" * (self.max_empty_rows + 1)
        return re.sub(pattern, replacement, text)

    def _normalize_spaces(self, text: str) -> str:
        """テーブル以外の行での複数スペースを1スペースに正規化する (FR-007)"""
        lines = text.split("\n")
        normalized = []
        for line in lines:
            # テーブル行（|で始まる行）はそのまま保持
            if line.startswith("|") or line.startswith("|-"):
                normalized.append(line)
            else:
                # 複数スペースを1スペースに正規化
                normalized.append(re.sub(r" {2,}", " ", line))
        return "\n".join(normalized)

    def _normalize_eof(self, text: str) -> str:
        """ファイル末尾を改行1つで終わるよう正規化する"""
        return text.rstrip("\n") + "\n"

    def escape_table_cell(self, cell_value: str) -> str:
        """
        Markdownテーブルセル内の特殊文字をエスケープする (FR-009)。

        テーブルセル内のパイプ文字（|）はMarkdownテーブル構文と衝突するため
        エスケープが必要。

        Args:
            cell_value: テーブルセルの値

        Returns:
            エスケープ済みの文字列
        """
        # テーブル区切りとして使われるパイプはエスケープ
        return cell_value.replace("|", r"\|")

    @staticmethod
    def get_merged_cells_info(excel_path: str) -> dict[str, list[str]]:
        """
        openpyxlを使ってExcelファイルの各シートの結合セル情報を取得する (FR-022)。

        Args:
            excel_path: Excelファイルのパス

        Returns:
            {シート名: [結合範囲文字列のリスト]} の辞書
        """
        import openpyxl

        wb = openpyxl.load_workbook(excel_path, data_only=True)
        merged_info: dict[str, list[str]] = {}
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            merged_info[sheet_name] = [str(r) for r in ws.merged_cells.ranges]
        wb.close()
        logger.debug(
            "結合セル情報を取得しました: %s シート",
            len(merged_info),
        )
        return merged_info

    @staticmethod
    def count_merged_cells_processed(excel_path: str) -> int:
        """
        Excelファイルに含まれる結合セル範囲の総数を返す（統計用）。

        Args:
            excel_path: Excelファイルのパス

        Returns:
            結合セル範囲の総数
        """
        merged_info = WhitespaceCleaner.get_merged_cells_info(excel_path)
        total = sum(len(ranges) for ranges in merged_info.values())
        logger.debug("結合セル範囲数: %d", total)
        return total

    @staticmethod
    def process_worksheet(sheet: Any) -> list[list[Any]]:
        """
        openpyxlワークシートの結合セルを処理し、値のあるセルのみ保持した
        2次元リストを返す (FR-022)。

        結合セル範囲の主セル（左上端）のみ値を保持し、他のセルは空白にする。

        Args:
            sheet: openpyxlのワークシートオブジェクト

        Returns:
            2次元リスト（行×列）。結合セルの非主セルは空文字列。
        """
        # 非主結合セルの位置を収集する
        non_primary_cells: set[tuple[int, int]] = set()
        for merged_range in sheet.merged_cells.ranges:
            min_row = merged_range.min_row
            min_col = merged_range.min_col
            for cell in merged_range.cells:
                row_idx, col_idx = cell
                # 主セル（左上端）以外をマーク
                if not (row_idx == min_row and col_idx == min_col):
                    non_primary_cells.add((row_idx, col_idx))

        # データを2次元リストに変換
        data: list[list[Any]] = []
        for row in sheet.iter_rows():
            row_data: list[Any] = []
            for cell in row:
                if (cell.row, cell.column) in non_primary_cells:
                    # 非主結合セルは空白
                    row_data.append("")
                else:
                    row_data.append(cell.value if cell.value is not None else "")
            data.append(row_data)

        logger.debug(
            "ワークシート処理完了: %d行, 非主結合セル数=%d",
            len(data),
            len(non_primary_cells),
        )
        return data
