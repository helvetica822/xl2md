"""
ExcelToMarkdownConverter - Markitdown + pandasの2段階変換パイプライン (T032, T035, T068)
"""

import logging
import time
from pathlib import Path
from typing import Any

from xl2md.core.cleaner import WhitespaceCleaner
from xl2md.core.exceptions import ConversionError
from xl2md.core.processor import PandasProcessor
from xl2md.core.validator import FileValidator

logger = logging.getLogger(__name__)


class ExcelToMarkdownConverter:
    """
    ExcelファイルをMarkdownに変換するメインクラス。

    Markitdown（基本変換）+ pandas（後処理加工）の2段階パイプラインで処理する。

    使用例:
        converter = ExcelToMarkdownConverter()
        result = converter.convert_file("input.xlsx", "output.md")
    """

    def __init__(
        self,
        clean_whitespace: bool = True,
        max_empty_rows: int = 1,
        aggressive_cleanup: bool = False,
    ) -> None:
        """
        Args:
            clean_whitespace: 空白クリーンアップを有効にするか（デフォルト: True）
            max_empty_rows: 許容する最大連続空行数（デフォルト: 1）
            aggressive_cleanup: 高度なクリーンアップを有効にするか（デフォルト: False）
                Trueの場合、空白セルの左詰め（FR-023）などの高度な処理を有効にする
        """
        self.clean_whitespace = clean_whitespace
        self.max_empty_rows = max_empty_rows
        self.aggressive_cleanup = aggressive_cleanup

        self._validator = FileValidator()
        self._processor = PandasProcessor(
            clean_whitespace=clean_whitespace,
            aggressive_cleanup=aggressive_cleanup,
        )
        self._cleaner = WhitespaceCleaner(
            max_empty_rows=max_empty_rows,
            remove_trailing_spaces=True,
            normalize_spaces=True,
        )

    def convert_file(self, excel_path: str, output_path: str) -> str:
        """
        ExcelファイルをMarkdownに変換してファイルに書き出す。

        Args:
            excel_path: 入力Excelファイルのパス
            output_path: 出力Markdownファイルのパス

        Returns:
            変換済みMarkdown文字列

        Raises:
            XL2MDError: バリデーションエラーまたは変換エラー
        """
        logger.info("変換を開始します: %s", excel_path)
        start_time = time.time()

        # バリデーション
        self._validator.validate(excel_path)

        # 変換実行
        markdown = self._run_pipeline(excel_path)

        # ファイルに書き出す
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(markdown, encoding="utf-8")

        elapsed = time.time() - start_time
        logger.info("変換完了: %s (%.2f秒)", output_path, elapsed)

        return markdown

    def convert_string(self, excel_path: str) -> str:
        """
        ExcelファイルをMarkdown文字列に変換する（ファイル出力なし）。

        Args:
            excel_path: 入力Excelファイルのパス

        Returns:
            変換済みMarkdown文字列

        Raises:
            XL2MDError: バリデーションエラーまたは変換エラー
        """
        logger.debug("文字列変換を開始: %s", excel_path)
        self._validator.validate(excel_path)
        return self._run_pipeline(excel_path)

    def _run_pipeline(self, excel_path: str) -> str:
        """
        Markitdown + pandas の2段階変換パイプラインを実行する。

        Stage 1: pandasでExcelを直接読み込み、DataFrameとしてMarkdownテーブルを生成
        Stage 2: WhitespaceCleanerでMarkdownを整形

        Args:
            excel_path: 入力Excelファイルのパス

        Returns:
            変換済みMarkdown文字列
        """
        try:
            # Stage 1: pandasでExcel → Markdownテーブル（シート別）
            logger.debug("Stage 1: pandasでExcelを読み込み中")
            stage1_start = time.time()
            sheet_tables = self._processor.process_excel(excel_path)
            stage1_ms = (time.time() - stage1_start) * 1000
            logger.debug("Stage 1完了: %.1fms, %d シート", stage1_ms, len(sheet_tables))

            # 複数シートを1つのMarkdownドキュメントに統合（FR-010）
            markdown = self._assemble_markdown(sheet_tables)

            # Stage 2: WhitespaceCleanerで整形
            if self.clean_whitespace:
                logger.debug("Stage 2: 空白クリーンアップ実行中")
                stage2_start = time.time()
                markdown = self._cleaner.clean(markdown)
                stage2_ms = (time.time() - stage2_start) * 1000
                logger.debug("Stage 2完了: %.1fms", stage2_ms)

            return markdown

        except Exception as e:
            from xl2md.core.exceptions import XL2MDError

            if isinstance(e, XL2MDError):
                raise
            raise ConversionError(
                f"変換中にエラーが発生しました: {e}"
            ) from e

    def _assemble_markdown(self, sheet_tables: dict[str, str]) -> str:
        """
        シート別のMarkdownテーブルを1つのドキュメントに統合する (FR-010)。

        Args:
            sheet_tables: {シート名: Markdownテーブル} の辞書

        Returns:
            統合済みMarkdown文字列
        """
        if not sheet_tables:
            return ""

        parts = []
        for sheet_name, table in sheet_tables.items():
            # シート名を見出し（## レベル）として追加
            parts.append(f"## {sheet_name}")
            parts.append("")
            parts.append(table)
            parts.append("")

        return "\n".join(parts)
