"""
xl2md CLI エントリーポイント (T038)

Click を使ったコマンドラインインターフェース。
サブコマンド:
  - xl2md convert: ExcelファイルをMarkdownに変換
  - xl2md web: FlaskによるWebサーバー起動
"""

import json
import logging
import sys
from pathlib import Path

import click

from xl2md.__version__ import __version__
from xl2md.core.converter import ExcelToMarkdownConverter
from xl2md.core.exceptions import XL2MDError


def setup_logging(verbose: bool = False) -> None:
    """ロギングを設定する"""
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )


@click.group()
@click.version_option(version=__version__, prog_name="xl2md")
def cli() -> None:
    """xl2md - ExcelファイルをMarkdown形式に変換するツール"""
    pass


@cli.command()
@click.argument("input_file", type=click.Path(exists=False))
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    default=None,
    help="出力ファイルパス（省略時は入力ファイル名の拡張子を.mdに変えたもの）",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="詳細ログを表示する",
)
@click.option(
    "--json",
    "output_json",
    is_flag=True,
    default=False,
    help="結果をJSON形式で出力する（スクリプト化用）",
)
@click.option(
    "--no-clean-whitespace",
    is_flag=True,
    default=False,
    help="空白クリーンアップを無効にする",
)
@click.option(
    "--max-empty-rows",
    type=int,
    default=1,
    show_default=True,
    help="許容する最大連続空行数",
)
@click.option(
    "--aggressive-cleanup",
    is_flag=True,
    default=False,
    help="高度なクリーンアップを有効にする（デフォルト: 無効）",
)
def convert(
    input_file: str,
    output: str | None,
    verbose: bool,
    output_json: bool,
    no_clean_whitespace: bool,
    max_empty_rows: int,
    aggressive_cleanup: bool,
) -> None:
    """ExcelファイルをMarkdownに変換する。

    INPUT_FILE: 変換するExcelファイルのパス（.xlsx形式）
    """
    setup_logging(verbose)
    logger = logging.getLogger(__name__)

    # 出力ファイルパスを決定
    input_path = Path(input_file)
    if output is None:
        output = str(input_path.with_suffix(".md"))

    clean_whitespace = not no_clean_whitespace

    if not output_json:
        click.echo(f"変換を開始します: {input_file}", err=True)

    try:
        converter = ExcelToMarkdownConverter(
            clean_whitespace=clean_whitespace,
            max_empty_rows=max_empty_rows,
            aggressive_cleanup=aggressive_cleanup,
        )
        result = converter.convert_file(input_file, output)

        if output_json:
            # JSON出力モード
            output_data = {
                "status": "completed",
                "input_file": input_file,
                "output_file": output,
                "statistics": {
                    "output_size_bytes": len(result.encode("utf-8")),
                },
                "warnings": [],
            }
            click.echo(json.dumps(output_data, ensure_ascii=False, indent=2))
        else:
            output_size = len(result.encode("utf-8"))
            click.echo(
                f"変換完了: {output} ({output_size / 1024:.1f}KB)", err=True
            )

        sys.exit(0)

    except XL2MDError as e:
        if output_json:
            error_data = {
                "status": "failed",
                "input_file": input_file,
                "output_file": output,
                "error": str(e),
            }
            click.echo(json.dumps(error_data, ensure_ascii=False, indent=2), err=True)
        else:
            click.echo(f"エラー: {e}", err=True)
        sys.exit(1)

    except Exception as e:
        logger.exception("予期しないエラーが発生しました")
        if output_json:
            error_data = {
                "status": "failed",
                "input_file": input_file,
                "error": f"予期しないエラー: {e}",
            }
            click.echo(json.dumps(error_data, ensure_ascii=False, indent=2), err=True)
        else:
            click.echo(f"予期しないエラーが発生しました: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--host",
    default="0.0.0.0",
    show_default=True,
    help="バインドするホストアドレス",
)
@click.option(
    "--port",
    default=5000,
    show_default=True,
    type=int,
    help="ポート番号",
)
@click.option(
    "--debug",
    is_flag=True,
    default=False,
    help="デバッグモードで起動する",
)
def web(host: str, port: int, debug: bool) -> None:
    """FlaskによるWebサーバーを起動する。"""
    setup_logging(debug)

    try:
        from xl2md.web.app import create_app

        app = create_app()
        click.echo(f"xl2md Webサーバーを起動しています: http://{host}:{port}")
        app.run(host=host, port=port, debug=debug)
    except ImportError as e:
        click.echo(f"Webモジュールの読み込みに失敗しました: {e}", err=True)
        sys.exit(1)
