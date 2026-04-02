"""
FileValidator - Excelファイルのバリデーション (T030)
"""

import logging
from pathlib import Path

from xl2md.core.exceptions import (
    FileSizeExceededError,
    InvalidExcelFileError,
    ProtectedFileError,
)
from xl2md.core.exceptions import FileNotFoundError as XL2MDFileNotFoundError

logger = logging.getLogger(__name__)

# ファイルサイズ上限: 50MB
MAX_FILE_SIZE = 50 * 1024 * 1024


class FileValidator:
    """Excelファイルのバリデーションを行うクラス"""

    def validate(self, file_path: str) -> None:
        """
        ファイルの各種バリデーションを実行する。

        Args:
            file_path: 検証対象ファイルのパス

        Raises:
            XL2MDFileNotFoundError: ファイルが存在しない場合
            InvalidExcelFileError: .xlsx形式でない場合
            FileSizeExceededError: ファイルサイズが50MBを超える場合
            ProtectedFileError: パスワード保護されている場合
        """
        path = Path(file_path)
        self._check_existence(path)
        self._check_format(path)
        self._check_size(path)
        self._check_protection(path)
        logger.debug("バリデーション成功: %s", file_path)

    def _check_existence(self, path: Path) -> None:
        """ファイルの存在確認"""
        if not path.exists():
            raise XL2MDFileNotFoundError(
                f"ファイルが見つかりません: {path}\n"
                f"ヒント: ファイルパスが正しいか確認してください"
            )
        if not path.is_file():
            raise XL2MDFileNotFoundError(
                f"指定されたパスはファイルではありません: {path}"
            )
        logger.debug("存在確認OK: %s", path)

    def _check_format(self, path: Path) -> None:
        """ファイル形式の確認（.xlsxのみ許可）"""
        if path.suffix.lower() != ".xlsx":
            raise InvalidExcelFileError(
                f"サポートされていない形式です: {path.suffix}\n"
                f"ヒント: .xlsx形式のファイルを指定してください"
            )
        logger.debug("形式確認OK: %s", path.suffix)

    def _check_size(self, path: Path) -> None:
        """ファイルサイズの確認（50MB以下）"""
        size = path.stat().st_size
        if size > MAX_FILE_SIZE:
            size_mb = size / 1024 / 1024
            raise FileSizeExceededError(
                f"ファイルサイズが上限（50MB）を超えています: {size_mb:.1f}MB\n"
                f"ヒント: ファイルを分割するか、不要なシート・データを削除してください"
            )
        logger.debug("サイズ確認OK: %.1fMB", size / 1024 / 1024)

    def _check_protection(self, path: Path) -> None:
        """パスワード保護の確認"""
        try:
            # openpyxlでファイルを開いてみる
            import openpyxl

            openpyxl.load_workbook(str(path), read_only=True)
            logger.debug("保護確認OK: %s", path)
        except Exception as e:
            error_msg = str(e).lower()
            if "password" in error_msg or "protected" in error_msg or "encrypted" in error_msg:
                raise ProtectedFileError(
                    f"パスワード保護されたファイルはサポートされていません\n"
                    f"ヒント: Excelでファイルを開き、パスワード保護を解除してから再試行してください"
                )
            # その他のエラーはInvalidExcelFileErrorとして扱う
            raise InvalidExcelFileError(
                f"無効なExcelファイルです: {e}\n"
                f"ヒント: 有効な.xlsx形式のファイルを指定してください"
            )
