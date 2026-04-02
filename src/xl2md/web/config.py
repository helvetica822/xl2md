"""
Flask アプリケーション設定 (T046)
"""

import os


class Config:
    """基底設定クラス"""

    # ファイルサイズ上限: 50MB
    MAX_CONTENT_LENGTH: int = 50 * 1024 * 1024

    # アップロードディレクトリ
    UPLOAD_FOLDER: str = os.environ.get("UPLOAD_DIR", "/tmp/xl2md_uploads")

    # 出力ディレクトリ
    OUTPUT_FOLDER: str = os.environ.get("OUTPUT_DIR", "/tmp/xl2md_outputs")

    # 許可する拡張子
    ALLOWED_EXTENSIONS: set[str] = {"xlsx"}

    # CORSの許可オリジン
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    # テストモード
    TESTING: bool = False


class DevelopmentConfig(Config):
    """開発環境設定"""

    DEBUG: bool = True
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]


class ProductionConfig(Config):
    """本番環境設定"""

    DEBUG: bool = False
    CORS_ORIGINS: list[str] = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173"
    ).split(",")


class TestingConfig(Config):
    """テスト環境設定"""

    TESTING: bool = True
    MAX_CONTENT_LENGTH: int = 50 * 1024 * 1024
    UPLOAD_FOLDER: str = "/tmp/xl2md_test_uploads"
    OUTPUT_FOLDER: str = "/tmp/xl2md_test_outputs"


def get_config(env: str | None = None) -> type[Config]:
    """環境名から設定クラスを返す"""
    configs: dict[str, type[Config]] = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig,
    }
    env_name = env or os.environ.get("FLASK_ENV", "development")
    return configs.get(env_name, DevelopmentConfig)
