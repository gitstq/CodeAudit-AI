"""Maintainability-focused audit rules."""

import re
from typing import List, Optional

from codeaudit_ai.core.models import IssueCategory, Severity
from codeaudit_ai.rules.base import LineRule
from codeaudit_ai.rules.registry import RuleRegistry


class LongLineRule(LineRule):
    """Detect lines that exceed recommended length."""

    id = "MAINT001"
    title = "Line Too Long"
    description = "Lines longer than 100 characters are harder to read."
    severity = Severity.LOW
    category = IssueCategory.MAINTAINABILITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]
    MAX_LENGTH = 100

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if len(line) > self.MAX_LENGTH and not line.strip().startswith("#"):
            return {
                "message": f"Line is {len(line)} characters (max recommended: {self.MAX_LENGTH}).",
                "suggestion": "Break into multiple lines or extract variables.",
            }
        return None


class TodoFixmeRule(LineRule):
    """Detect TODO and FIXME comments."""

    id = "MAINT002"
    title = "TODO/FIXME Found"
    description = "Unresolved TODO or FIXME comments indicate incomplete work."
    severity = Severity.INFO
    category = IssueCategory.MAINTAINABILITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        match = re.search(r"(?i)(TODO|FIXME|HACK|XXX|BUG)\s*[:\-]?\s*(.+)?", line)
        if match:
            keyword = match.group(1).upper()
            detail = match.group(2) or "No details provided"
            return {
                "message": f"{keyword} comment found: {detail.strip()}",
                "suggestion": "Address or create a ticket to track this item.",
            }
        return None


class DeepNestingRule(LineRule):
    """Detect deeply nested code blocks."""

    id = "MAINT003"
    title = "Deeply Nested Code"
    description = "Code nested more than 4 levels deep is hard to understand."
    severity = Severity.MEDIUM
    category = IssueCategory.MAINTAINABILITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]
    MAX_DEPTH = 4

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        indent = len(line) - len(line.lstrip())
        depth = indent // 4  # Assuming 4-space indentation

        if depth > self.MAX_DEPTH:
            return {
                "message": f"Code is nested {depth} levels deep (max recommended: {self.MAX_DEPTH}).",
                "suggestion": "Extract nested logic into separate functions.",
            }
        return None


class BareExceptRule(LineRule):
    """Detect bare except clauses."""

    id = "MAINT004"
    title = "Bare Except Clause"
    description = "Bare 'except:' catches SystemExit and KeyboardInterrupt."
    severity = Severity.MEDIUM
    category = IssueCategory.MAINTAINABILITY
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if re.search(r"^\s*except\s*:\s*$", line):
            return {
                "message": "Bare 'except:' catches all exceptions including SystemExit.",
                "suggestion": "Use 'except Exception:' or specify the exact exception types.",
            }
        return None


class UnusedImportRule(LineRule):
    """Detect potentially unused imports."""

    id = "MAINT005"
    title = "Potentially Unused Import"
    description = "Import may not be used in the file."
    severity = Severity.LOW
    category = IssueCategory.MAINTAINABILITY
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        match = re.search(r"^\s*import\s+(\w+)|^\s*from\s+\S+\s+import\s+(\w+)", line)
        if match:
            module = match.group(1) or match.group(2)
            # Simple check: is module name used elsewhere (not in import lines)
            used = False
            for i, other_line in enumerate(all_lines):
                if i != line_number - 1 and not other_line.strip().startswith(("import", "from")):
                    if re.search(rf"\b{module}\b", other_line):
                        used = True
                        break
            if not used:
                return {
                    "message": f"Import '{module}' may be unused.",
                    "suggestion": "Remove unused imports to keep code clean.",
                }
        return None


class FunctionLengthRule(LineRule):
    """Detect overly long functions."""

    id = "MAINT006"
    title = "Function Too Long"
    description = "Functions longer than 50 lines may do too much."
    severity = Severity.LOW
    category = IssueCategory.MAINTAINABILITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]
    MAX_LINES = 50

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        # Check if this is a function definition
        if re.search(r"^\s*(def\s+\w+|function\s+\w+|func\s+\w+)", line):
            # Count lines until next function or end of file
            func_lines = 0
            base_indent = len(line) - len(line.lstrip())
            for next_line in all_lines[line_number:]:
                if next_line.strip() == "":
                    continue
                next_indent = len(next_line) - len(next_line.lstrip())
                # Check if new function/class at same or lower indent
                if next_indent <= base_indent and re.search(
                    r"^\s*(def\s+\w+|class\s+\w+|function\s+\w+|func\s+\w+)", next_line
                ):
                    break
                func_lines += 1

            if func_lines > self.MAX_LINES:
                return {
                    "message": f"Function spans {func_lines} lines (max recommended: {self.MAX_LINES}).",
                    "suggestion": "Break into smaller, single-responsibility functions.",
                }
        return None


class MagicNumberRule(LineRule):
    """Detect magic numbers."""

    id = "MAINT007"
    title = "Magic Number"
    description = "Unnamed numeric literals make code harder to understand."
    severity = Severity.INFO
    category = IssueCategory.MAINTAINABILITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]
    ALLOWED = {"0", "1", "2", "10", "100", "1000", "-1"}

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        # Skip comments and strings
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("//"):
            return None

        matches = re.finditer(r"(?<![\w.])\d{3,}(?:\.\d+)?(?![\w.])", line)
        for match in matches:
            num = match.group()
            if num not in self.ALLOWED:
                return {
                    "message": f"Magic number '{num}' found without explanation.",
                    "suggestion": f"Define a constant: MAX_RETRY_COUNT = {num}",
                }
        return None


def register(registry: RuleRegistry) -> None:
    """Register all maintainability rules."""
    registry.register(LongLineRule())
    registry.register(TodoFixmeRule())
    registry.register(DeepNestingRule())
    registry.register(BareExceptRule())
    registry.register(UnusedImportRule())
    registry.register(FunctionLengthRule())
    registry.register(MagicNumberRule())
