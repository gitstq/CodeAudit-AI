"""Base rule class for CodeAudit-AI."""

import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional

from codeaudit_ai.core.models import Issue, IssueCategory, RuleConfig, Severity


class BaseRule(ABC):
    """Base class for all audit rules."""

    id: str = ""
    title: str = ""
    description: str = ""
    severity: Severity = Severity.MEDIUM
    category: IssueCategory = IssueCategory.BEST_PRACTICE
    languages: List[str] = []

    def check(
        self,
        file_path: Path,
        content: str,
        lines: List[str],
        config: Optional[RuleConfig] = None,
    ) -> List[Issue]:
        """Run the rule check."""
        severity = config.severity if config and config.severity else self.severity
        return self._check(file_path, content, lines, severity, config)

    @abstractmethod
    def _check(
        self,
        file_path: Path,
        content: str,
        lines: List[str],
        severity: Severity,
        config: Optional[RuleConfig],
    ) -> List[Issue]:
        """Implement rule logic."""
        pass

    def _create_issue(
        self,
        file_path: Path,
        line_number: int,
        message: str,
        severity: Severity,
        snippet: Optional[str] = None,
        suggestion: Optional[str] = None,
    ) -> Issue:
        """Create an issue instance."""
        return Issue(
            rule_id=self.id,
            title=self.title,
            description=message,
            severity=severity,
            category=self.category,
            file_path=file_path,
            line_start=line_number,
            snippet=snippet,
            suggestion=suggestion,
        )


class RegexRule(BaseRule):
    """Rule based on regex pattern matching."""

    pattern: str = ""
    message_template: str = ""
    suggestion_template: str = ""

    def _check(
        self,
        file_path: Path,
        content: str,
        lines: List[str],
        severity: Severity,
        config: Optional[RuleConfig],
    ) -> List[Issue]:
        issues = []
        compiled = re.compile(self.pattern)

        for i, line in enumerate(lines, 1):
            if compiled.search(line):
                # Skip if it's a comment (basic check)
                stripped = line.strip()
                if stripped.startswith("#") or stripped.startswith("//"):
                    continue

                issues.append(
                    self._create_issue(
                        file_path=file_path,
                        line_number=i,
                        message=self.message_template,
                        severity=severity,
                        snippet=line.strip(),
                        suggestion=self.suggestion_template,
                    )
                )

        return issues


class LineRule(BaseRule):
    """Rule that checks specific line conditions."""

    def _check(
        self,
        file_path: Path,
        content: str,
        lines: List[str],
        severity: Severity,
        config: Optional[RuleConfig],
    ) -> List[Issue]:
        issues = []
        for i, line in enumerate(lines, 1):
            result = self.check_line(line, i, lines)
            if result:
                issues.append(
                    self._create_issue(
                        file_path=file_path,
                        line_number=i,
                        message=result["message"],
                        severity=severity,
                        snippet=line.strip(),
                        suggestion=result.get("suggestion"),
                    )
                )
        return issues

    @abstractmethod
    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        """Check a single line. Return dict with 'message' and optional 'suggestion'."""
        pass
