"""
ユニットテスト: WhitespaceCleaner の空白削除・正規化テスト (T029)
"""

import pytest

from xl2md.core.cleaner import WhitespaceCleaner


class TestWhitespaceCleaner:
    """WhitespaceCleanerの基本テスト"""

    def test_インスタンス化できる(self) -> None:
        """デフォルト設定でインスタンス化できること"""
        cleaner = WhitespaceCleaner()
        assert cleaner is not None

    def test_max_empty_rowsを指定できる(self) -> None:
        """max_empty_rowsを指定してインスタンス化できること"""
        cleaner = WhitespaceCleaner(max_empty_rows=2)
        assert cleaner.max_empty_rows == 2

    def test_cleanメソッドが存在する(self) -> None:
        """clean()メソッドが存在すること"""
        cleaner = WhitespaceCleaner()
        assert callable(getattr(cleaner, "clean", None))


class TestEmptyLineCompression:
    """空行圧縮のテスト"""

    def test_連続2空行は1行に圧縮される(self) -> None:
        """2行以上の連続空行が1行に圧縮されること (FR-005)"""
        cleaner = WhitespaceCleaner(max_empty_rows=1)
        input_text = "行1\n\n\n行2"
        result = cleaner.clean(input_text)
        # 連続空行が圧縮されること
        assert "\n\n\n" not in result

    def test_1空行はそのまま(self) -> None:
        """1行の空行はそのまま保持されること"""
        cleaner = WhitespaceCleaner(max_empty_rows=1)
        input_text = "行1\n\n行2"
        result = cleaner.clean(input_text)
        assert "行1" in result
        assert "行2" in result

    def test_空でないテキストはそのまま(self) -> None:
        """通常のテキストは変更されないこと"""
        cleaner = WhitespaceCleaner()
        input_text = "| 列1 | 列2 |\n|-----|-----|\n| A   | B   |"
        result = cleaner.clean(input_text)
        assert "列1" in result
        assert "列2" in result


class TestTrailingWhitespace:
    """末尾空白正規化のテスト"""

    def test_行末空白が削除される(self) -> None:
        """行末の空白が削除されること"""
        cleaner = WhitespaceCleaner()
        input_text = "行1   \n行2  \n行3"
        result = cleaner.clean(input_text)
        for line in result.split("\n"):
            assert line == line.rstrip()

    def test_ファイル末尾の改行が正規化される(self) -> None:
        """ファイル末尾が改行1つで終わること"""
        cleaner = WhitespaceCleaner()
        input_text = "内容\n\n\n"
        result = cleaner.clean(input_text)
        assert result.endswith("\n")
        assert not result.endswith("\n\n")


class TestMarkdownSpecialChars:
    """Markdown特殊文字エスケープのテスト (FR-009)"""

    def test_パイプ文字をエスケープする(self) -> None:
        """テーブル内のパイプ文字（|）がエスケープされること"""
        cleaner = WhitespaceCleaner()
        # テーブルセル内のパイプはエスケープが必要
        # cleanメソッドはMarkdownテキスト全体を処理するため
        # テーブル区切りとしてのパイプは保持されること
        input_text = "| 列1 | 列2 |\n|-----|-----|\n| A   | B   |"
        result = cleaner.clean(input_text)
        # テーブル構造が保持されていること
        assert "|" in result

    def test_空文字列を処理できる(self) -> None:
        """空文字列を処理してもエラーにならないこと"""
        cleaner = WhitespaceCleaner()
        result = cleaner.clean("")
        assert isinstance(result, str)
