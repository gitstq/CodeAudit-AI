"""Performance-focused audit rules."""

import re
from typing import List, Optional

from codeaudit_ai.core.models import IssueCategory, Severity
from codeaudit_ai.rules.base import LineRule
from codeaudit_ai.rules.registry import RuleRegistry


class ListInLoopRule(LineRule):
    """Detect list/dict operations inside loops that could be optimized."""

    id = "PERF001"
    title = "Inefficient Loop Operation"
    description = "Creating lists or dicts inside loops is inefficient."
    severity = Severity.MEDIUM
    category = IssueCategory.PERFORMANCE
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if re.search(r"for\s+\w+\s+in\s+range\s*\(\s*len\s*\(", line):
            return {
                "message": "Using range(len()) is unpythonic and slower than direct iteration.",
                "suggestion": "Use 'for item in iterable:' or enumerate() if index is needed.",
            }
        return None


class StringConcatInLoopRule(LineRule):
    """Detect string concatenation in loops."""

    id = "PERF002"
    title = "String Concatenation in Loop"
    description = "String concatenation with += in loops is O(n^2). Use join() instead."
    severity = Severity.MEDIUM
    category = IssueCategory.PERFORMANCE
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        # Check if we're inside a loop (simple heuristic)
        in_loop = False
        for prev_line in all_lines[max(0, line_number - 10) : line_number - 1]:
            if re.search(r"^\s*(for|while)\s+", prev_line):
                in_loop = True
                break

        if in_loop and re.search(r"\+\=\s*['\"]", line):
            return {
                "message": "String concatenation with += inside loop is inefficient.",
                "suggestion": "Collect strings in a list and use ''.join() after the loop.",
            }
        return None


class RepeatedMethodCallRule(LineRule):
    """Detect repeated method calls that could be cached."""

    id = "PERF003"
    title = "Repeated Method Call"
    description = "Calling the same method multiple times with the same arguments."
    severity = Severity.LOW
    category = IssueCategory.PERFORMANCE
    languages = ["python", "javascript", "typescript"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        # Simple heuristic: len() called multiple times on same variable
        match = re.search(r"len\s*\(\s*(\w+)\s*\)", line)
        if match:
            var_name = match.group(1)
            # Check if same pattern appears again in nearby lines
            for other_line in all_lines[max(0, line_number - 5) : min(len(all_lines), line_number + 5)]:
                if other_line != line and f"len({var_name})" in other_line:
                    return {
                        "message": f"Repeated len({var_name}) calls. Consider caching the result.",
                        "suggestion": f"Store len({var_name}) in a variable before the loop/condition.",
                    }
        return None


class NestedLoopRule(LineRule):
    """Detect deeply nested loops."""

    id = "PERF004"
    title = "Deeply Nested Loop"
    description = "Nested loops have O(n^m) complexity and can be slow."
    severity = Severity.MEDIUM
    category = IssueCategory.PERFORMANCE
    languages = ["python", "javascript", "typescript", "go", "java"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        indent = len(line) - len(line.lstrip())
        loop_count = 0

        for prev_line in all_lines[max(0, line_number - 20) : line_number]:
            prev_indent = len(prev_line) - len(prev_line.lstrip())
            if prev_indent < indent and re.search(r"^\s*(for|while)\s+", prev_line):
                loop_count += 1

        if loop_count >= 3:
            return {
                "message": f"Detected {loop_count} levels of nested loops. Complexity may be too high.",
                "suggestion": "Consider using set operations, map/filter, or algorithmic improvements.",
            }
        return None


class GlobalVariableAccessRule(LineRule):
    """Detect frequent global variable access in loops."""

    id = "PERF005"
    title = "Global Variable in Hot Path"
    description = "Accessing global variables inside loops is slower than local variables."
    severity = Severity.LOW
    category = IssueCategory.PERFORMANCE
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        # Check if inside a loop
        in_loop = False
        for prev_line in all_lines[max(0, line_number - 15) : line_number - 1]:
            if re.search(r"^\s*(for|while)\s+", prev_line):
                in_loop = True
                break

        if in_loop and "global " in line:
            return {
                "message": "Global variable access inside loop is slower than local access.",
                "suggestion": "Cache global values in local variables before the loop.",
            }
        return None


def register(registry: RuleRegistry) -> None:
    """Register all performance rules."""
    registry.register(ListInLoopRule())
    registry.register(StringConcatInLoopRule())
    registry.register(RepeatedMethodCallRule())
    registry.register(NestedLoopRule())
    registry.register(GlobalVariableAccessRule())
