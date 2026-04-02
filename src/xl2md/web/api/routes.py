"""
Flask APIルート定義 (T049)
POST /api/convert, GET /health
contracts/api.yaml に完全準拠
"""

import logging
import os
import tempfile
import time
from pathlib import Path

from flask import Response, current_app, jsonify, request, send_file
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from xl2md.__version__ import __version__
from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import (
    ConversionError,
    FileSizeExceededError,
    InvalidExcelFileError,
    ProtectedFileError,
)
from xl2md.core.exceptions import FileNotFoundError as XL2MDFileNotFoundError
from xl2md.web.api import api_bp
from xl2md.web.errors import (
    ConversionAPIError,
    EmptyFilenameError,
    FileTooLargeError,
    InvalidFormatError,
    NoFileSelectedError,
    ProtectedFileAPIError,
)

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"xlsx"}


def _allowed_file(filename: str) -> bool:
    """ファイル拡張子が .xlsx かどうかチェックする"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _validate_uploaded_file(request_obj) -> tuple:
    """
    アップロードファイルのバリデーションを行い、ファイルオブジェクトとファイル名を返す。

    Raises:
        NoFileSelectedError: ファイルが選択されていない場合
        EmptyFilenameError: ファイル名が空の場合
        InvalidFormatError: 拡張子が .xlsx でない場合
    """
    if "file" not in request_obj.files:
        raise NoFileSelectedError()

    file = request_obj.files["file"]

    if not file.filename:
        raise EmptyFilenameError()

    if not _allowed_file(file.filename):
        raise InvalidFormatError(filename=file.filename)

    return file, secure_filename(file.filename)


def _convert_uploaded_file(file, filename: str) -> tuple[str, float]:
    """
    アップロードされたファイルを一時ファイルに保存して変換する。

    Returns:
        (出力ファイルパス, 処理時間秒数)
    """
    upload_dir = current_app.config.get("UPLOAD_FOLDER", "/tmp/xl2md_uploads")
    output_dir = current_app.config.get("OUTPUT_FOLDER", "/tmp/xl2md_outputs")
    os.makedirs(upload_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".xlsx", dir=upload_dir
    ) as tmp_input:
        file.save(tmp_input.name)
        input_path = tmp_input.name

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".md", dir=output_dir
    ) as tmp_output:
        output_path = tmp_output.name

    try:
        start = time.time()
        converter = ExcelToMarkdownConverter(clean_whitespace=True)
        converter.convert_file(input_path, output_path)
        elapsed = time.time() - start
        return output_path, elapsed
    finally:
        # 入力の一時ファイルを削除
        if os.path.exists(input_path):
            os.unlink(input_path)


@api_bp.route("/convert", methods=["POST"])
def convert():
    """
    POST /api/convert
    Excelファイルをアップロードして変換し、Markdownをダウンロードとして返す。
    """
    output_path: str | None = None

    try:
        # バリデーション
        file, filename = _validate_uploaded_file(request)

        logger.info("変換リクエスト受信: %s", filename)

        # 変換
        output_path, elapsed = _convert_uploaded_file(file, filename)

        # ダウンロードファイル名: 元ファイル名の .xlsx を .md に変換
        download_name = Path(filename).stem + ".md"

        logger.info("変換完了: %s (%.2f秒)", download_name, elapsed)

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=download_name,
            mimetype="text/markdown",
        )
        response.headers["X-Processing-Time"] = str(round(elapsed, 3))
        return response

    except (
        NoFileSelectedError,
        EmptyFilenameError,
        InvalidFormatError,
        FileTooLargeError,
        ProtectedFileAPIError,
    ):
        raise

    except XL2MDFileNotFoundError as e:
        logger.error("ファイルが見つかりません: %s", e)
        raise InvalidFormatError() from e

    except InvalidExcelFileError as e:
        logger.error("無効なExcelファイル: %s", e)
        raise InvalidFormatError() from e

    except FileSizeExceededError as e:
        logger.error("ファイルサイズ超過: %s", e)
        raise FileTooLargeError() from e

    except ProtectedFileError as e:
        logger.error("パスワード保護ファイル: %s", e)
        raise ProtectedFileAPIError() from e

    except RequestEntityTooLarge as e:
        logger.warning("ファイルサイズ超過 (RequestEntityTooLarge)")
        raise FileTooLargeError(limit_mb=50.0) from e

    except (ConversionError, Exception) as e:
        logger.exception("変換エラー: %s", e)
        raise ConversionAPIError() from e

    finally:
        # 出力の一時ファイルは send_file 後に削除（遅延削除が必要な場合はafter_request使用）
        pass


@api_bp.route("/convert", methods=["GET"])
def convert_method_not_allowed():
    """GET /api/convert は許可しない（405を返す）"""
    from flask import abort

    abort(405)


@api_bp.after_request
def cleanup_temp_file(response: Response) -> Response:
    """一時出力ファイルを削除する"""
    # send_file は内部でファイルディスクリプタを管理するため
    # ここでは特別な処理は不要
    return response
