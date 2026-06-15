"""Tests for audit rules."""

from pathlib import Path

from codeaudit_ai.rules.security import (
    DebugModeRule,
    EvalUsageRule,
    HardcodedSecretRule,
    InsecureDeserializationRule,
    SQLInjectionRule,
    WeakHashRule,
)


class TestSecurityRules:
    """Test security rules."""

    def test_hardcoded_secret(self):
        """Test hardcoded secret detection."""
        rule = HardcodedSecretRule()
        issues = rule._check(
            Path("test.py"),
            "api_key = 'sk-1234567890abcdef'",
            ["api_key = 'sk-1234567890abcdef'"],
            rule.severity,
            None,
        )
        assert len(issues) == 1
        assert issues[0].rule_id == "SEC001"

    def test_eval_usage(self):
        """Test eval() detection."""
        rule = EvalUsageRule()
        issues = rule.check_line("result = eval(user_input)", 1, ["result = eval(user_input)"])
        assert issues is not None
        assert "eval" in issues["message"]

    def test_sql_injection(self):
        """Test SQL injection detection."""
        rule = SQLInjectionRule()
        issues = rule.check_line(
            "cursor.execute('SELECT * FROM users WHERE id = ' + user_id)",
            1,
            ["cursor.execute('SELECT * FROM users WHERE id = ' + user_id)"],
        )
        assert issues is not None
        assert "SQL injection" in issues["message"]

    def test_debug_mode(self):
        """Test debug mode detection."""
        rule = DebugModeRule()
        issues = rule.check_line("DEBUG = True", 1, ["DEBUG = True"])
        assert issues is not None
        assert "DEBUG" in issues["message"]

    def test_weak_hash(self):
        """Test weak hash detection."""
        rule = WeakHashRule()
        issues = rule.check_line("hashlib.md5(data).hexdigest()", 1, ["hashlib.md5(data).hexdigest()"])
        assert issues is not None
        assert "MD5" in issues["message"]

    def test_insecure_deserialization(self):
        """Test insecure deserialization detection."""
        rule = InsecureDeserializationRule()
        issues = rule.check_line("data = pickle.loads(raw)", 1, ["data = pickle.loads(raw)"])
        assert issues is not None
        assert "pickle" in issues["message"]
