"""
コントラクトテスト: POST /api/convert Web APIテスト (T043)
contracts/api.yaml に準拠
"""

import io
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"


@pytest.fixture
def app():
    """Flaskアプリのテスト用インスタンスを作成する"""
    from xl2md.web.app import create_app

    app = create_app(testing=True)
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Flaskテストクライアントを返す"""
    return app.test_client()


class TestHealthEndpoint:
    """GET /health エンドポイントのコントラクトテスト"""

    def test_healthは200を返す(self, client) -> None:
        """GET /health が 200 を返すこと"""
        response = client.get("/health")
        assert response.status_code == 200

    def test_healthはJSONを返す(self, client) -> None:
        """GET /health が JSON を返すこと"""
        response = client.get("/health")
        data = response.get_json()
        assert data is not None

    def test_healthのレスポンスにstatusが含まれる(self, client) -> None:
        """GET /health のレスポンスに status フィールドが含まれること"""
        response = client.get("/health")
        data = response.get_json()
        assert "status" in data
        assert data["status"] == "ok"

    def test_healthのレスポンスにserviceが含まれる(self, client) -> None:
        """GET /health のレスポンスに service フィールドが含まれること"""
        response = client.get("/health")
        data = response.get_json()
        assert "service" in data

    def test_healthのレスポンスにversionが含まれる(self, client) -> None:
        """GET /health のレスポンスに version フィールドが含まれること"""
        response = client.get("/health")
        data = response.get_json()
        assert "version" in data
        assert "0.1.0" in data["version"]


class TestConvertEndpoint:
    """POST /api/convert エンドポイントのコントラクトテスト"""

    def test_ファイルなしは400を返す(self, client) -> None:
        """ファイルなしリクエストは 400 を返すこと"""
        response = client.post("/api/convert")
        assert response.status_code == 400

    def test_ファイルなしのエラーコードはNO_FILE_SELECTED(self, client) -> None:
        """ファイルなしのエラーコードが NO_FILE_SELECTED であること"""
        response = client.post("/api/convert")
        data = response.get_json()
        assert data is not None
        assert data.get("code") == "NO_FILE_SELECTED"

    def test_空ファイル名は400を返す(self, client) -> None:
        """空ファイル名は 400 を返すこと"""
        response = client.post(
            "/api/convert",
            data={"file": (io.BytesIO(b""), "")},
            content_type="multipart/form-data",
        )
        assert response.status_code == 400

    def test_非xlsx形式は400を返す(self, client) -> None:
        """非.xlsxファイルは 400 を返すこと"""
        response = client.post(
            "/api/convert",
            data={"file": (io.BytesIO(b"a,b,c"), "test.csv")},
            content_type="multipart/form-data",
        )
        assert response.status_code == 400

    def test_非xlsx形式のエラーコードはINVALID_FORMAT(self, client) -> None:
        """非.xlsxファイルのエラーコードが INVALID_FORMAT であること"""
        response = client.post(
            "/api/convert",
            data={"file": (io.BytesIO(b"a,b,c"), "test.csv")},
            content_type="multipart/form-data",
        )
        data = response.get_json()
        assert data is not None
        assert data.get("code") == "INVALID_FORMAT"

    def test_正常なxlsxは200を返す(self, client) -> None:
        """正常なxlsxファイルは 200 を返すこと"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        assert response.status_code == 200

    def test_正常変換はContent_Dispositionヘッダーを返す(self, client) -> None:
        """正常変換は Content-Disposition ヘッダーを返すこと"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        assert "Content-Disposition" in response.headers
        assert "attachment" in response.headers["Content-Disposition"]

    def test_正常変換のレスポンスにMarkdownが含まれる(self, client) -> None:
        """正常変換のレスポンスにMarkdownテーブルが含まれること"""
        with open(SIMPLE_XLSX, "rb") as f:
            response = client.post(
                "/api/convert",
                data={"file": (f, "simple.xlsx")},
                content_type="multipart/form-data",
            )
        content = response.data.decode("utf-8")
        assert "|" in content

    def test_エラーレスポンスにerrorフィールドが含まれる(self, client) -> None:
        """エラーレスポンスに error フィールドが含まれること"""
        response = client.post("/api/convert")
        data = response.get_json()
        assert data is not None
        assert "error" in data

    def test_エラーレスポンスにcodeフィールドが含まれる(self, client) -> None:
        """エラーレスポンスに code フィールドが含まれること"""
        response = client.post("/api/convert")
        data = response.get_json()
        assert data is not None
        assert "code" in data
