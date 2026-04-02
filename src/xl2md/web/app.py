"""
Flask アプリケーションファクトリ (T050)
create_app() パターンで設定・Blueprintを組み込む
"""

import logging

from flask import Flask, jsonify
from flask_cors import CORS

from xl2md.__version__ import __version__
from xl2md.web.config import Config, TestingConfig, get_config
from xl2md.web.errors import register_error_handlers

logger = logging.getLogger(__name__)


def create_app(
    config: type[Config] | None = None,
    testing: bool = False,
) -> Flask:
    """
    Flaskアプリケーションを生成して返す（アプリケーションファクトリパターン）。

    Args:
        config: 使用する設定クラス（省略時は環境変数から自動選択）
        testing: テストモードで起動するか

    Returns:
        設定済みのFlaskアプリケーション
    """
    app = Flask(__name__)

    # 設定を適用
    if testing:
        app.config.from_object(TestingConfig)
    elif config is not None:
        app.config.from_object(config)
    else:
        app.config.from_object(get_config())

    # CORS設定（開発環境: Vite dev serverからのアクセスを許可）
    cors_origins = app.config.get("CORS_ORIGINS", ["http://localhost:5173"])
    CORS(app, resources={r"/api/*": {"origins": cors_origins}})

    logger.info("xl2md Webアプリケーションを初期化中 (version: %s)", __version__)

    # エラーハンドラーを登録
    register_error_handlers(app)

    # Blueprint を /api プレフィックスで登録
    from xl2md.web.api import api_bp

    app.register_blueprint(api_bp, url_prefix="/api")

    # ヘルスチェックエンドポイント（/health）
    @app.route("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "service": "xl2md-api",
                "version": __version__,
            }
        )

    logger.info("Flaskアプリケーション初期化完了")
    return app
