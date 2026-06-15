"""Core code analysis engine."""

import fnmatch
import os
import re
import time
from pathlib import Path
from typing import Dict, List, Optional, Set

from codeaudit_ai.core.models import (
    AnalysisResult,
    AnalysisSummary,
    Config,
    FileResult,
    Issue,
    IssueCategory,
    Severity,
)
from codeaudit_ai.rules.registry import RuleRegistry


class CodeAnalyzer:
    """Main code analysis engine."""

    LANGUAGE_MAP = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".go": "go",
        ".rs": "rust",
        ".java": "java",
    }

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.registry = RuleRegistry()
        self._load_rules()

    def _load_rules(self) -> None:
        """Load all built-in rules."""
        from codeaudit_ai.rules import security, performance, maintainability

        security.register(self.registry)
        performance.register(self.registry)
        maintainability.register(self.registry)

    def _detect_language(self, file_path: Path) -> Optional[str]:
        """Detect programming language from file extension."""
        ext = file_path.suffix.lower()
        return self.LANGUAGE_MAP.get(ext)

    def _should_analyze(self, file_path: Path) -> bool:
        """Check if a file should be analyzed."""
        str_path = str(file_path)

        # Check exclude patterns
        for pattern in self.config.exclude_patterns:
            if fnmatch.fnmatch(str_path, pattern) or fnmatch.fnmatch(file_path.name, pattern):
                return False
            if pattern.endswith("/") and pattern.rstrip("/") in str_path.split(os.sep):
                return False

        # Check include patterns
        included = False
        for pattern in self.config.include_patterns:
            if fnmatch.fnmatch(file_path.name, pattern):
                included = True
                break

        if not included:
            return False

        # Check file size
        try:
            size_kb = file_path.stat().st_size / 1024
            if size_kb > self.config.max_file_size_kb:
                return False
        except OSError:
            return False

        return True

    def _find_files(self, project_path: Path) -> List[Path]:
        """Find all files to analyze."""
        files = []
        for root, dirs, files_in_dir in os.walk(project_path):
            # Filter out excluded directories
            dirs[:] = [
                d
                for d in dirs
                if not any(
                    fnmatch.fnmatch(d, pat.rstrip("/")) or fnmatch.fnmatch(d, pat)
                    for pat in self.config.exclude_patterns
                )
            ]

            for filename in files_in_dir:
                file_path = Path(root) / filename
                if self._should_analyze(file_path):
                    files.append(file_path)

        return sorted(files)

    def _analyze_file(self, file_path: Path) -> FileResult:
        """Analyze a single file."""
        language = self._detect_language(file_path)
        if not language:
            return FileResult(
                file_path=file_path,
                language="unknown",
                issues=[],
                analyzed=False,
                error="Unsupported language",
            )

        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as e:
            return FileResult(
                file_path=file_path,
                language=language,
                issues=[],
                analyzed=False,
                error=str(e),
            )

        lines = content.split("\n")
        issues: List[Issue] = []

        # Run all applicable rules
        for rule in self.registry.get_rules_for_language(language):
            rule_config = next(
                (r for r in self.config.rules if r.id == rule.id), None
            )
            if rule_config and not rule_config.enabled:
                continue

            try:
                rule_issues = rule.check(file_path, content, lines, rule_config)
                issues.extend(rule_issues)
            except Exception:
                continue

        return FileResult(
            file_path=file_path,
            language=language,
            issues=issues,
            lines_of_code=len(lines),
            analyzed=True,
        )

    def analyze(self, project_path: Path) -> AnalysisResult:
        """Run full project analysis."""
        start_time = time.time()
        project_path = project_path.resolve()

        files = self._find_files(project_path)
        file_results: List[FileResult] = []

        for file_path in files:
            result = self._analyze_file(file_path)
            file_results.append(result)

        # Build summary
        summary = AnalysisSummary()
        summary.total_files = len(file_results)
        summary.total_lines = sum(r.lines_of_code for r in file_results if r.analyzed)
        summary.total_issues = sum(len(r.issues) for r in file_results)

        for result in file_results:
            for issue in result.issues:
                summary.issues_by_severity[issue.severity] = (
                    summary.issues_by_severity.get(issue.severity, 0) + 1
                )
                summary.issues_by_category[issue.category] = (
                    summary.issues_by_category.get(issue.category, 0) + 1
                )

        summary.duration_seconds = round(time.time() - start_time, 2)

        return AnalysisResult(
            project_path=project_path,
            file_results=file_results,
            summary=summary,
        )
