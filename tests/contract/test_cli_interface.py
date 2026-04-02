"""
コントラクトテスト: xl2md convert コマンドのCLIインターフェーステスト (T025)
"""

import os
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from xl2md.cli.main import cli

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
SIMPLE_XLSX = FIXTURES_DIR / "simple.xlsx"


class TestCLIContract:
    """xl2md CLIコントラクトテスト"""

    def setup_method(self) -> None:
        self.runner = CliRunner()

    def test_cliが起動できる(self) -> None:
        """xl2md コマンドが起動できること"""
        result = self.runner.invoke(cli, ["--help"])
        assert result.exit_code == 0

    def test_convertサブコマンドが存在する(self) -> None:
        """xl2md convert サブコマンドが存在すること"""
        result = self.runner.invoke(cli, ["convert", "--help"])
        assert result.exit_code == 0

    def test_convertは入力ファイルを必須引数として受け取る(self) -> None:
        """convert コマンドは入力ファイルパスを必須引数として受け取ること"""
        result = self.runner.invoke(cli, ["convert"])
        assert result.exit_code != 0  # 引数なしはエラー

    def test_convertは成功時に終了コード0を返す(self) -> None:
        """変換成功時に終了コード0を返すこと"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli, ["convert", str(SIMPLE_XLSX), "--output", output_path]
            )
            assert result.exit_code == 0, f"終了コードが0でない: {result.output}"
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_convertは出力オプション_oを受け取る(self) -> None:
        """-o オプションが使えること"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli, ["convert", str(SIMPLE_XLSX), "-o", output_path]
            )
            assert result.exit_code == 0
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_verboseオプションが使える(self) -> None:
        """--verbose / -v オプションが使えること"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli, ["convert", str(SIMPLE_XLSX), "-o", output_path, "--verbose"]
            )
            assert result.exit_code == 0
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_jsonオプションが使える(self) -> None:
        """--json オプションで結果をJSON形式で出力できること"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli, ["convert", str(SIMPLE_XLSX), "-o", output_path, "--json"]
            )
            assert result.exit_code == 0
            import json
            output = json.loads(result.output)
            assert "status" in output
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_no_clean_whitespaceオプションが使える(self) -> None:
        """--no-clean-whitespace オプションが使えること"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli,
                [
                    "convert",
                    str(SIMPLE_XLSX),
                    "-o",
                    output_path,
                    "--no-clean-whitespace",
                ],
            )
            assert result.exit_code == 0
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_max_empty_rowsオプションが使える(self) -> None:
        """--max-empty-rows オプションが使えること"""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            output_path = f.name
        try:
            result = self.runner.invoke(
                cli,
                [
                    "convert",
                    str(SIMPLE_XLSX),
                    "-o",
                    output_path,
                    "--max-empty-rows",
                    "2",
                ],
            )
            assert result.exit_code == 0
        finally:
            if Path(output_path).exists():
                os.unlink(output_path)

    def test_存在しないファイルは非ゼロ終了コードを返す(self) -> None:
        """存在しないファイルを指定した場合、非ゼロの終了コードを返すこと"""
        result = self.runner.invoke(
            cli, ["convert", "/存在しない/ファイル.xlsx", "-o", "/tmp/out.md"]
        )
        assert result.exit_code != 0

    def test_versionオプションが使える(self) -> None:
        """--version オプションが使えること"""
        result = self.runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output
