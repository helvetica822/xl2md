"""
PandasProcessor - pandasによるDataFrame空白処理とMarkdownテーブル生成 (T033, T066)
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


class PandasProcessor:
    """
    pandasを使ってExcelのDataFrameを処理し、Markdownテーブルを生成するクラス。

    - 空白行・空列の削除（FR-006）
    - 空白セルの左詰め（FR-023）
    - Markdownテーブル生成
    """

    def __init__(
        self,
        clean_whitespace: bool = True,
        aggressive_cleanup: bool = False,
    ) -> None:
        """
        Args:
            clean_whitespace: 空白クリーンアップを行うか（デフォルト: True）
            aggressive_cleanup: 高度なクリーンアップを行うか（デフォルト: False）
                Trueの場合、空白セルの左詰め（FR-023）を有効にする
        """
        self.clean_whitespace = clean_whitespace
        self.aggressive_cleanup = aggressive_cleanup

    def process_excel(self, excel_path: str) -> dict[str, str]:
        """
        Excelファイルを全シート読み込み、各シートのMarkdownテーブルを返す。

        Args:
            excel_path: Excelファイルのパス

        Returns:
            {シート名: Markdownテーブル文字列} の辞書
        """
        logger.info("Excelファイルをpandasで読み込み中: %s", excel_path)

        # 全シートを読み込む（sheet_name=None で辞書形式で返る）
        sheets: dict[str, pd.DataFrame] = pd.read_excel(
            excel_path, sheet_name=None, dtype=str, keep_default_na=False
        )  # type: ignore[assignment]

        result: dict[str, str] = {}
        stats = {"empty_rows": 0, "empty_cols": 0}

        for sheet_name, df in sheets.items():
            logger.debug("シート処理中: %s (%d行 x %d列)", sheet_name, len(df), len(df.columns))

            if self.clean_whitespace:
                df, sheet_stats = self.clean_dataframe(df)
                stats["empty_rows"] += sheet_stats["empty_rows"]
                stats["empty_cols"] += sheet_stats["empty_cols"]

            if df.empty:
                logger.debug("シート '%s' はデータなし、スキップします", sheet_name)
                continue

            markdown_table = self._to_markdown(df)
            result[sheet_name] = markdown_table

        logger.info(
            "pandas処理完了: %d シート, 空行 %d行削除, 空列 %d列削除",
            len(result),
            stats["empty_rows"],
            stats["empty_cols"],
        )
        return result

    def clean_dataframe(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
        """
        DataFrameの空白クリーンアップを行う。

        Args:
            df: 処理対象のDataFrame

        Returns:
            (クリーンアップ済みDataFrame, 統計情報辞書)
        """
        original_rows = len(df)
        original_cols = len(df.columns)

        # 空文字列をNaNに変換してからdropna
        df = df.replace("", pd.NA)

        # 完全に空の行を削除（FR-005相当 - pandas段階での処理）
        df = df.dropna(how="all")

        # 完全に空の列を削除（FR-006）
        df = df.dropna(axis=1, how="all")

        # NaNを空文字列に戻す
        df = df.fillna("")

        # インデックスをリセット
        df = df.reset_index(drop=True)

        # 高度なクリーンアップ: 空白セルの左詰め（FR-023）
        if self.aggressive_cleanup:
            df = self.left_justify_rows(df)
            logger.debug("空白セル左詰め処理を適用しました")

        stats = {
            "empty_rows": original_rows - len(df),
            "empty_cols": original_cols - len(df.columns),
        }

        logger.debug(
            "クリーンアップ: %d行削除, %d列削除",
            stats["empty_rows"],
            stats["empty_cols"],
        )
        return df, stats

    def left_justify_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        各行で空白セル以外の値を左側に詰める (FR-023)。

        行内の空でない値を左に寄せ、右側を空文字で埋める。

        Args:
            df: 処理対象のDataFrame

        Returns:
            左詰め済みのDataFrame
        """

        def shift_row_left(row: pd.Series) -> pd.Series:
            """1行分の値を左に詰める"""
            values = row.tolist()
            non_empty = [v for v in values if v != "" and pd.notna(v)]
            padding = [""] * (len(values) - len(non_empty))
            return pd.Series(non_empty + padding, index=row.index)

        result = df.apply(shift_row_left, axis=1)
        logger.debug("左詰め処理完了: %d行", len(result))
        return result

    def _to_markdown(self, df: pd.DataFrame) -> str:
        """
        DataFrameをMarkdownテーブル形式に変換する。

        Args:
            df: 変換対象のDataFrame

        Returns:
            Markdownテーブル文字列
        """
        if df.empty:
            return ""

        # tabulateを使ってMarkdownテーブルを生成
        try:
            markdown = df.to_markdown(index=False)
            if markdown is None:
                return ""
            return str(markdown)
        except Exception as e:
            logger.warning("to_markdown()が失敗、フォールバック使用: %s", e)
            return self._fallback_to_markdown(df)

    def _fallback_to_markdown(self, df: pd.DataFrame) -> str:
        """tabulateが使えない場合のMarkdownテーブル生成フォールバック"""
        headers = list(df.columns)
        rows = df.values.tolist()

        lines = []
        # ヘッダー行
        lines.append("| " + " | ".join(str(h) for h in headers) + " |")
        # セパレーター行
        lines.append("| " + " | ".join("---" for _ in headers) + " |")
        # データ行
        for row in rows:
            lines.append("| " + " | ".join(str(cell) for cell in row) + " |")

        return "\n".join(lines)
