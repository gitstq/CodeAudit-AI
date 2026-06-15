"""Security-focused audit rules."""

import re
from pathlib import Path
from typing import List, Optional

from codeaudit_ai.core.models import IssueCategory, RuleConfig, Severity
from codeaudit_ai.rules.base import LineRule, RegexRule
from codeaudit_ai.rules.registry import RuleRegistry


class HardcodedSecretRule(RegexRule):
    """Detect hardcoded secrets and API keys."""

    id = "SEC001"
    title = "Hardcoded Secret Detected"
    description = "Potential hardcoded API key, password, or secret found in source code."
    severity = Severity.CRITICAL
    category = IssueCategory.SECURITY
    languages = ["python", "javascript", "typescript", "go", "rust", "java"]
    pattern = r"(?i)(api[_-]?key|password|secret|token)\s*[=:]\s*[\"'][^\"']{8,}[\"']"
    message_template = "Hardcoded secret detected. Use environment variables or a secrets manager."
    suggestion_template = "Replace with os.environ.get('SECRET_NAME') or similar."


class SQLInjectionRule(LineRule):
    """Detect potential SQL injection vulnerabilities."""

    id = "SEC002"
    title = "Potential SQL Injection"
    description = "String concatenation or formatting in SQL queries may lead to SQL injection."
    severity = Severity.CRITICAL
    category = IssueCategory.SECURITY
    languages = ["python", "javascript", "typescript", "java"]

    SQL_PATTERNS = [
        r"(?i)(execute|query|cursor\.execute)\s*\(\s*['\"].*\+",
        r"(?i)(SELECT|INSERT|UPDATE|DELETE).*\+",
        r"(?i)f['\"].*(SELECT|INSERT|UPDATE|DELETE).*{.*}.*['\"]",
    ]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        for pattern in self.SQL_PATTERNS:
            if re.search(pattern, line):
                return {
                    "message": "Potential SQL injection via string formatting. Use parameterized queries.",
                    "suggestion": "Use prepared statements or ORM query builders instead of string concatenation.",
                }
        return None


class EvalUsageRule(LineRule):
    """Detect dangerous eval/exec usage."""

    id = "SEC003"
    title = "Dangerous eval/exec Usage"
    description = "eval() or exec() can execute arbitrary code and pose security risks."
    severity = Severity.HIGH
    category = IssueCategory.SECURITY
    languages = ["python", "javascript", "typescript"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if re.search(r"\beval\s*\(", line) and not line.strip().startswith("#"):
            return {
                "message": "eval() usage detected. This can execute arbitrary code.",
                "suggestion": "Use json.loads() for JSON, or ast.literal_eval() for safe evaluation.",
            }
        if re.search(r"\bexec\s*\(", line) and "# noqa" not in line:
            return {
                "message": "exec() usage detected. This can execute arbitrary code.",
                "suggestion": "Refactor to avoid dynamic code execution.",
            }
        return None


class InsecureDeserializationRule(LineRule):
    """Detect insecure deserialization."""

    id = "SEC004"
    title = "Insecure Deserialization"
    description = "pickle.loads() and similar can execute arbitrary code during deserialization."
    severity = Severity.HIGH
    category = IssueCategory.SECURITY
    languages = ["python"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if "pickle.loads" in line or "pickle.load" in line:
            return {
                "message": "Insecure deserialization with pickle detected.",
                "suggestion": "Use json.loads() or msgpack with proper validation instead.",
            }
        if "yaml.load(" in line and "Loader" not in line:
            return {
                "message": "yaml.load() without explicit Loader is unsafe.",
                "suggestion": "Use yaml.safe_load() or specify yaml.SafeLoader.",
            }
        return None


class DebugModeRule(LineRule):
    """Detect debug mode enabled in production code."""

    id = "SEC005"
    title = "Debug Mode Enabled"
    description = "Debug mode should not be enabled in production."
    severity = Severity.MEDIUM
    category = IssueCategory.SECURITY
    languages = ["python", "javascript", "typescript"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if re.search(r"DEBUG\s*=\s*True", line):
            return {
                "message": "DEBUG=True detected. Ensure this is not deployed to production.",
                "suggestion": "Set DEBUG=False in production and use environment variables.",
            }
        if re.search(r"app\.run\(.*debug\s*=\s*True", line):
            return {
                "message": "Flask debug mode enabled.",
                "suggestion": "Remove debug=True before deployment.",
            }
        return None


class WeakHashRule(LineRule):
    """Detect usage of weak hash algorithms."""

    id = "SEC006"
    title = "Weak Cryptographic Hash"
    description = "MD5 and SHA1 are cryptographically broken and should not be used for security."
    severity = Severity.HIGH
    category = IssueCategory.SECURITY
    languages = ["python", "javascript", "typescript", "go", "java"]

    def check_line(
        self, line: str, line_number: int, all_lines: List[str]
    ) -> Optional[dict]:
        if re.search(r"hashlib\.md5\(", line):
            return {
                "message": "MD5 is cryptographically broken. Do not use for security purposes.",
                "suggestion": "Use hashlib.sha256() or bcrypt/argon2 for password hashing.",
            }
        if re.search(r"hashlib\.sha1\(", line):
            return {
                "message": "SHA1 is cryptographically weak.",
                "suggestion": "Use hashlib.sha256() for general hashing.",
            }
        return None


def register(registry: RuleRegistry) -> None:
    """Register all security rules."""
    registry.register(HardcodedSecretRule())
    registry.register(SQLInjectionRule())
    registry.register(EvalUsageRule())
    registry.register(InsecureDeserializationRule())
    registry.register(DebugModeRule())
    registry.register(WeakHashRule())
