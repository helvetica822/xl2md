"""xl2md カスタム例外階層"""


class XL2MDError(Exception):
    """すべてのxl2md例外の基底クラス"""

    pass


class FileNotFoundError(XL2MDError):
    """入力ファイルが存在しない場合の例外"""

    pass


class InvalidExcelFileError(XL2MDError):
    """無効なExcelファイル形式の場合の例外"""

    pass


class FileSizeExceededError(XL2MDError):
    """ファイルサイズが上限（50MB）を超えている場合の例外"""

    pass


class ProtectedFileError(XL2MDError):
    """パスワード保護されたファイルの場合の例外"""

    pass


class ConversionError(XL2MDError):
    """変換処理中にエラーが発生した場合の例外"""

    pass
