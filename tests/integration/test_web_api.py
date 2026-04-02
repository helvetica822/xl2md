"""
統合テスト: Flaskテストクライアントによるファイルアップロード・変換テスト (T044)
"""

import io
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"
MULTI_SHEET_XLSX = FIXTURES_DIR / "multi_sheet.xlsx"
WITH_WHITESPACE_XLSX = FIXTURES_DIR / "with_whitespace.xlsx"


@pytest.fixture
def app():
    from xl2md.web.app import create_app

    app = create_app(testing=True)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


class TestConvertIntegration:
    """変換エンドポイントの統合テスト"""

    def test_simple_xlsxを変換できる(self, client) -> None:
        """simple.xlsx が変換できること"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        assert response.status_code == 200
        content = response.data.decode("utf-8")
        assert "|" in content

    def test_変換結果にシートデータが含まれる(self, client) -> None:
        """変換結果にExcelシートのデータが含まれること"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        content = response.data.decode("utf-8")
        assert "田中太郎" in content

    def test_複数シートxlsxを変換できる(self, client) -> None:
        """multi_sheet.xlsx が変換できること"""
        with open(MULTI_SHEET_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "multi_sheet.xlsx")},
                content_type="multipart/form-data",
            )
        assert response.status_code == 200

    def test_ダウンロードファイル名はmd拡張子(self, client) -> None:
        """ダウンロードファイル名が .md 拡張子であること"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        disposition = response.headers.get("Content-Disposition", "")
        assert ".md" in disposition

    def test_大きくないxlsxは5秒以内に変換完了する(self, client) -> None:
        """通常のxlsxが5秒以内に変換できること"""
        import time

        with open(SIMPLE_XLSX, "rb") as f:
            start = time.time()
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
            elapsed = time.time() - start

        assert response.status_code == 200
        assert elapsed < 5.0


class TestErrorHandlingIntegration:
    """エラーハンドリングの統合テスト"""

    def test_ファイルなしは400(self, client) -> None:
        response = client.post("/api/convert")
        assert response.status_code == 400

    def test_txtファイルは400(self, client) -> None:
        response = client.post(
            "/api/convert",
            data={"file": (io.BytesIO(b"hello"), "test.txt")},
            content_type="multipart/form-data",
        )
        assert response.status_code == 400

    def test_50MB超は413を返す(self, client) -> None:
        """50MBを超えるファイルは 413 を返すこと"""
        # Flask の MAX_CONTENT_LENGTH で制限される
        large_data = b"x" * (51 * 1024 * 1024)
        response = client.post(
            "/api/convert",
            data={"file": (io.BytesIO(large_data), "large.xlsx")},
            content_type="multipart/form-data",
        )
        assert response.status_code in (400, 413)
