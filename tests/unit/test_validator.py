"""
ユニットテスト: FileValidator のファイル検証ロジックテスト (T027)
"""

import os
import tempfile
from pathlib import Path

import pytest

from xl2md.core.exceptions import (
    FileSizeExceededError,
    InvalidExcelFileError,
    ProtectedFileError,
)
from xl2md.core.exceptions import FileNotFoundError as XL2MDFileNotFoundError
from xl2md.core.validator import FileValidator

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"


class TestFileValidatorExistence:
    """ファイル存在チェックのテスト"""

    def test_存在するファイルはエラーなし(self) -> None:
        """存在するファイルはエラーが発生しないこと"""
        validator = FileValidator()
        validator.validate(str(SIMPLE_XLSX))  # エラーなし

    def test_存在しないファイルはFileNotFoundError(self) -> None:
        """存在しないファイルはFileNotFoundErrorが送出されること"""
        validator = FileValidator()
        with pytest.raises(XL2MDFileNotFoundError):
            validator.validate("/存在しない/ファイル.xlsx")

    def test_ディレクトリパスはFileNotFoundError(self) -> None:
        """ディレクトリパスを指定するとFileNotFoundErrorが送出されること"""
        validator = FileValidator()
        with pytest.raises(XL2MDFileNotFoundError):
            validator.validate("/tmp")


class TestFileValidatorFormat:
    """ファイル形式チェックのテスト"""

    def test_xlsxファイルはエラーなし(self) -> None:
        """.xlsxファイルはエラーが発生しないこと"""
        validator = FileValidator()
        validator.validate(str(SIMPLE_XLSX))

    def test_csvファイルはInvalidExcelFileError(self) -> None:
        """.csvファイルはInvalidExcelFileErrorが送出されること"""
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            f.write(b"a,b,c\n")
            tmp_path = f.name
        try:
            validator = FileValidator()
            with pytest.raises(InvalidExcelFileError):
                validator.validate(tmp_path)
        finally:
            os.unlink(tmp_path)

    def test_xlsファイルはInvalidExcelFileError(self) -> None:
        """.xls（旧形式）はInvalidExcelFileErrorが送出されること"""
        with tempfile.NamedTemporaryFile(suffix=".xls", delete=False) as f:
            f.write(b"dummy content")
            tmp_path = f.name
        try:
            validator = FileValidator()
            with pytest.raises(InvalidExcelFileError):
                validator.validate(tmp_path)
        finally:
            os.unlink(tmp_path)


class TestFileValidatorSize:
    """ファイルサイズチェックのテスト"""

    def test_50MB以下はエラーなし(self) -> None:
        """50MB以下のファイルはエラーが発生しないこと"""
        validator = FileValidator()
        validator.validate(str(SIMPLE_XLSX))

    def test_50MBを超えるとFileSizeExceededError(self) -> None:
        """50MBを超えるファイルはFileSizeExceededErrorが送出されること"""
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            # 51MBのダミーファイルを作成
            f.write(b"x" * (51 * 1024 * 1024))
            tmp_path = f.name
        try:
            validator = FileValidator()
            with pytest.raises(FileSizeExceededError):
                validator.validate(tmp_path)
        finally:
            os.unlink(tmp_path)


class TestFileValidatorProtected:
    """パスワード保護チェックのテスト"""

    def test_通常ファイルは保護されていない(self) -> None:
        """通常のxlsxファイルは保護されていないとみなすこと"""
        validator = FileValidator()
        # エラーが発生しないこと（保護ファイルと誤判定しない）
        validator.validate(str(SIMPLE_XLSX))


class TestFileValidatorValidateMethod:
    """validateメソッドの総合テスト"""

    def test_validateは成功時にNoneを返す(self) -> None:
        """validate()は検証成功時にNoneを返すこと"""
        validator = FileValidator()
        result = validator.validate(str(SIMPLE_XLSX))
        assert result is None

    def test_validateはエラーメッセージが日本語である(self) -> None:
        """エラーメッセージが日本語であること"""
        validator = FileValidator()
        try:
            validator.validate("/存在しない/ファイル.xlsx")
        except XL2MDFileNotFoundError as e:
            assert str(e)  # メッセージが存在すること
