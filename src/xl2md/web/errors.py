"""
Flask APIエラーハンドラーと例外クラス (T047)
"""

import logging
from typing import Any

from flask import Flask, jsonify
from werkzeug.exceptions import RequestEntityTooLarge

logger = logging.getLogger(__name__)


class APIError(Exception):
    """APIエラーの基底クラス"""

    status_code: int = 500
    code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        """JSONレスポンス用の辞書を返す"""
        result: dict[str, Any] = {
            "error": self.message,
            "code": self.code,
        }
        if self.details:
            result["details"] = self.details
        return result


class NoFileSelectedError(APIError):
    """ファイルが選択されていない場合のエラー"""

    status_code = 400
    code = "NO_FILE_SELECTED"

    def __init__(self) -> None:
        super().__init__("ファイルが選択されていません")


class EmptyFilenameError(APIError):
    """ファイル名が空の場合のエラー"""

    status_code = 400
    code = "EMPTY_FILENAME"

    def __init__(self) -> None:
        super().__init__("ファイル名が空です")


class InvalidFormatError(APIError):
    """無効なファイル形式のエラー"""

    status_code = 400
    code = "INVALID_FORMAT"

    def __init__(self, filename: str = "") -> None:
        super().__init__(
            "サポートされていない形式です。.xlsxファイルを選択してください",
            details={"filename": filename} if filename else {},
        )


class FileTooLargeError(APIError):
    """ファイルサイズ超過のエラー"""

    status_code = 413
    code = "FILE_TOO_LARGE"

    def __init__(self, size_mb: float = 0.0, limit_mb: float = 50.0) -> None:
        super().__init__(
            f"ファイルサイズが上限（{limit_mb:.0f}MB）を超えています",
            details={"size_mb": size_mb, "limit_mb": limit_mb},
        )


class ProtectedFileAPIError(APIError):
    """パスワード保護ファイルのエラー"""

    status_code = 400
    code = "PROTECTED_FILE"

    def __init__(self) -> None:
        super().__init__("パスワード保護されたファイルはサポートされていません")


class ConversionAPIError(APIError):
    """変換処理エラー"""

    status_code = 500
    code = "CONVERSION_ERROR"

    def __init__(self, message: str = "変換中にエラーが発生しました") -> None:
        super().__init__(message)


class InternalAPIError(APIError):
    """内部サーバーエラー"""

    status_code = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message: str = "内部サーバーエラーが発生しました") -> None:
        super().__init__(message)


def register_error_handlers(app: Flask) -> None:
    """Flaskアプリにエラーハンドラーを登録する"""

    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        logger.warning("APIエラー [%s]: %s", error.code, error.message)
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    @app.errorhandler(RequestEntityTooLarge)
    def handle_too_large(error):
        logger.warning("ファイルサイズ超過エラー")
        api_error = FileTooLargeError(limit_mb=50.0)
        response = jsonify(api_error.to_dict())
        response.status_code = 413
        return response

    @app.errorhandler(404)
    def handle_not_found(error):
        response = jsonify({
            "error": "リソースが見つかりません",
            "code": "NOT_FOUND",
        })
        response.status_code = 404
        return response

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        response = jsonify({
            "error": "メソッドが許可されていません",
            "code": "METHOD_NOT_ALLOWED",
        })
        response.status_code = 405
        return response

    @app.errorhandler(500)
    def handle_server_error(error):
        logger.error("内部サーバーエラー: %s", error)
        api_error = InternalAPIError()
        response = jsonify(api_error.to_dict())
        response.status_code = 500
        return response
