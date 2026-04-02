"""
パフォーマンステスト: 大規模Excelファイルの変換速度テスト (T073)

SC-001: 10シート・1000行を5秒以内に変換
SC-005: 50MB近いファイル処理を正常に完了
"""

import os
import tempfile
import time
from pathlib import Path

import pytest

from xl2md.core.converter import ExcelToMarkdownConverter

FIXTURES_DIR = Path(__file__).parent.parent / "integration" / "fixtures"
LARGE_XLSX = FIXTURES_DIR / "large.xlsx"

# 成功基準（SC-001）: 5秒以内
PERFORMANCE_LIMIT_SECONDS = 5.0


class TestLargeFilePerformance:
    """大規模ファイルのパフォーマンステスト"""

    def setup_method(self) -> None:
        self.converter = ExcelToMarkdownConverter()
        self.tmp_files: list[str] = []

    def teardown_method(self) -> None:
        for path in self.tmp_files:
            if Path(path).exists():
                os.unlink(path)

    def _tmp_output(self) -> str:
        f = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
        f.close()
        self.tmp_files.append(f.name)
        return f.name

    @pytest.mark.timeout(10)
    def test_大規模ファイルが5秒以内に変換できる(self) -> None:
        """10シート・1000行のExcelファイルが5秒以内に変換されること (SC-001)"""
        if not LARGE_XLSX.exists():
            pytest.skip("large.xlsx フィクスチャが見つかりません")

        output = self._tmp_output()
        start_time = time.time()
        result = self.converter.convert_file(str(LARGE_XLSX), output)
        elapsed = time.time() - start_time

        assert elapsed < PERFORMANCE_LIMIT_SECONDS, (
            f"変換に {elapsed:.2f}秒かかりました（上限: {PERFORMANCE_LIMIT_SECONDS}秒）"
        )
        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.timeout(10)
    def test_大規模ファイルの出力が有効なMarkdown(self) -> None:
        """大規模ファイルの変換結果が有効なMarkdownであること"""
        if not LARGE_XLSX.exists():
            pytest.skip("large.xlsx フィクスチャが見つかりません")

        output = self._tmp_output()
        result = self.converter.convert_file(str(LARGE_XLSX), output)

        # テーブル形式が含まれること
        assert "|" in result
        # シート見出しが含まれること
        assert "##" in result

    @pytest.mark.timeout(10)
    def test_出力ファイルが正常に作成される(self) -> None:
        """大規模ファイルの変換後に出力ファイルが作成されること"""
        if not LARGE_XLSX.exists():
            pytest.skip("large.xlsx フィクスチャが見つかりません")

        output = self._tmp_output()
        self.converter.convert_file(str(LARGE_XLSX), output)

        assert Path(output).exists()
        assert Path(output).stat().st_size > 0


class TestFileSizeHandling:
    """ファイルサイズ処理テスト (SC-005)"""

    def test_large_xlsxのファイルサイズが許容範囲内(self) -> None:
        """large.xlsxのサイズが50MB上限以内であること (SC-005)"""
        if not LARGE_XLSX.exists():
            pytest.skip("large.xlsx フィクスチャが見つかりません")

        size_mb = LARGE_XLSX.stat().st_size / (1024 * 1024)
        assert size_mb <= 50, f"ファイルサイズが上限を超えています: {size_mb:.1f}MB"

    def test_変換後のMarkdownファイルサイズが妥当(self) -> None:
        """変換後のMarkdownファイルサイズが合理的な範囲内であること"""
        if not LARGE_XLSX.exists():
            pytest.skip("large.xlsx フィクスチャが見つかりません")

        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            tmp_path = f.name

        try:
            converter = ExcelToMarkdownConverter()
            result = converter.convert_file(str(LARGE_XLSX), tmp_path)

            # 出力サイズが0より大きいこと
            output_size = Path(tmp_path).stat().st_size
            assert output_size > 0

            # 出力サイズが入力の100倍を超えないこと（妥当性チェック）
            input_size = LARGE_XLSX.stat().st_size
            assert output_size < input_size * 100

        finally:
            if Path(tmp_path).exists():
                os.unlink(tmp_path)
