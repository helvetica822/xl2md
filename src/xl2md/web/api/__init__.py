"""Flask Blueprint "api" 定義"""

from flask import Blueprint

api_bp = Blueprint("api", __name__)

from xl2md.web.api import routes  # noqa: E402, F401
