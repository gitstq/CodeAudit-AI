"""Tests for the code analyzer."""

import tempfile
from pathlib import Path

import pytest

from codeaudit_ai.core.analyzer import CodeAnalyzer
from codeaudit_ai.core.models import Config, Severity


class TestCodeAnalyzer:
    """Test cases for CodeAnalyzer."""

    def test_analyze_empty_project(self):
        """Test analyzing an empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            analyzer = CodeAnalyzer()
            result = analyzer.analyze(Path(tmpdir))
            assert result.summary.total_files == 0
            assert result.summary.total_issues == 0

    def test_analyze_python_file_with_issues(self):
        """Test analyzing a Python file with known issues."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = Path(tmpdir) / "test.py"
            test_file.write_text("""
import os
import sys  # unused import

password = "secret123"  # hardcoded secret

def process():
    eval("1 + 1")  # dangerous eval
    for i in range(len([1,2,3])):  # inefficient
        pass
""")
            analyzer = CodeAnalyzer()
            result = analyzer.analyze(Path(tmpdir))

            assert result.summary.total_files == 1
            assert result.summary.total_issues > 0

            # Check for specific issues
            all_issues = []
            for fr in result.file_results:
                all_issues.extend(fr.issues)

            rule_ids = [i.rule_id for i in all_issues]
            assert "SEC001" in rule_ids  # Hardcoded secret
            assert "SEC003" in rule_ids  # Eval usage
            assert "PERF001" in rule_ids  # range(len())
            assert "MAINT005" in rule_ids  # Unused import

    def test_analyze_safe_python_file(self):
        """Test analyzing a clean Python file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = Path(tmpdir) / "safe.py"
            test_file.write_text("""
def greet(name: str) -> str:
    return f"Hello, {name}!"

if __name__ == "__main__":
    print(greet("World"))
""")
            analyzer = CodeAnalyzer()
            result = analyzer.analyze(Path(tmpdir))

            assert result.summary.total_files == 1
            # Should have minimal or no issues
            assert result.summary.total_issues <= 1

    def test_exclude_patterns(self):
        """Test that exclude patterns work."""
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "node_modules").mkdir()
            (Path(tmpdir) / "node_modules" / "bad.js").write_text("eval('bad')")
            (Path(tmpdir) / "good.py").write_text("x = 1")

            config = Config()
            analyzer = CodeAnalyzer(config)
            result = analyzer.analyze(Path(tmpdir))

            # Should only analyze good.py, not files in node_modules
            assert result.summary.total_files == 1

    def test_severity_filtering(self):
        """Test that severity levels are correctly assigned."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = Path(tmpdir) / "test.py"
            test_file.write_text('api_key = "sk-1234567890abcdef"\n')

            analyzer = CodeAnalyzer()
            result = analyzer.analyze(Path(tmpdir))

            all_issues = []
            for fr in result.file_results:
                all_issues.extend(fr.issues)

            assert len(all_issues) > 0
            assert all_issues[0].severity == Severity.CRITICAL
