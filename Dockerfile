FROM python:3.11-slim

# 作業ディレクトリの設定
WORKDIR /app

# システム依存関係のインストール
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Poetryのインストール
RUN pip install --no-cache-dir poetry==1.7.1

# 依存関係ファイルをコピー
COPY pyproject.toml poetry.lock* ./

# 依存関係のインストール（ルートパッケージを除く）
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# アプリケーションコードをコピー
COPY src/ ./src/

# PYTHONPATHにsrcを追加してパッケージを認識させる
ENV PYTHONPATH=/app/src

# アップロードと出力用ディレクトリを作成
RUN mkdir -p /app/uploads /app/outputs

# ポートの公開（Webインターフェース用）
EXPOSE 5000

# ヘルスチェック
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# デフォルトコマンド（Webサーバー起動）
CMD ["python", "-m", "flask", "--app", "xl2md.web.app:create_app()", "run", "--host", "0.0.0.0", "--port", "5000"]
