"""Rule registry for managing and accessing audit rules."""

from typing import Dict, List, Optional

from codeaudit_ai.rules.base import BaseRule


class RuleRegistry:
    """Registry for all audit rules."""

    def __init__(self):
        self._rules: Dict[str, BaseRule] = {}

    def register(self, rule: BaseRule) -> None:
        """Register a rule."""
        self._rules[rule.id] = rule

    def get_rule(self, rule_id: str) -> Optional[BaseRule]:
        """Get a rule by ID."""
        return self._rules.get(rule_id)

    def get_all_rules(self) -> List[BaseRule]:
        """Get all registered rules."""
        return list(self._rules.values())

    def get_rules_for_language(self, language: str) -> List[BaseRule]:
        """Get all rules applicable to a language."""
        return [rule for rule in self._rules.values() if language in rule.languages]

    def get_rules_by_category(self, category: str) -> List[BaseRule]:
        """Get rules by category."""
        return [rule for rule in self._rules.values() if rule.category.value == category]
