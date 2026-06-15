"""Optimization plan generator."""

from pathlib import Path
from typing import Dict, List

from codeaudit_ai.core.models import (
    AnalysisResult,
    Issue,
    IssueCategory,
    OptimizationPlan,
    OptimizationTask,
    Severity,
)


class OptimizationPlanner:
    """Generates intelligent optimization plans from analysis results."""

    EFFORT_MAP = {
        Severity.CRITICAL: "4h-8h",
        Severity.HIGH: "2h-4h",
        Severity.MEDIUM: "30min-2h",
        Severity.LOW: "5min-30min",
        Severity.INFO: "5min",
    }

    def generate_plan(self, result: AnalysisResult) -> OptimizationPlan:
        """Generate optimization plan from analysis results."""
        # Group issues by category and severity
        grouped: Dict[IssueCategory, List[Issue]] = {}
        for file_result in result.file_results:
            for issue in file_result.issues:
                if issue.category not in grouped:
                    grouped[issue.category] = []
                grouped[issue.category].append(issue)

        tasks: List[OptimizationTask] = []

        # Create tasks for each category, sorted by severity
        for category, issues in grouped.items():
            issues.sort(key=lambda i: (
                Severity.CRITICAL,
                Severity.HIGH,
                Severity.MEDIUM,
                Severity.LOW,
                Severity.INFO,
            ).index(i.severity))

            # Group by severity within category
            severity_groups: Dict[Severity, List[Issue]] = {}
            for issue in issues:
                if issue.severity not in severity_groups:
                    severity_groups[issue.severity] = []
                severity_groups[issue.severity].append(issue)

            for severity, sev_issues in severity_groups.items():
                affected_files = list(set(issue.file_path for issue in sev_issues))

                task = OptimizationTask(
                    title=f"[{severity.upper()}] Fix {category.value} issues ({len(sev_issues)} found)",
                    description=self._generate_description(category, severity, sev_issues),
                    priority=self._severity_to_priority(severity),
                    severity=severity,
                    category=category,
                    affected_files=affected_files[:10],  # Limit to first 10
                    estimated_effort=self.EFFORT_MAP.get(severity, "1h"),
                    related_issues=[issue.rule_id for issue in sev_issues[:5]],
                    steps=self._generate_steps(category, severity, sev_issues),
                )
                tasks.append(task)

        # Sort tasks by priority
        tasks.sort(key=lambda t: t.priority)

        critical_count = sum(1 for t in tasks if t.severity == Severity.CRITICAL)
        high_count = sum(1 for t in tasks if t.severity == Severity.HIGH)

        return OptimizationPlan(
            title="CodeAudit-AI Optimization Plan",
            description=self._generate_plan_description(result),
            tasks=tasks,
            total_estimated_effort=self._calculate_total_effort(tasks),
            critical_count=critical_count,
            high_count=high_count,
        )

    def _severity_to_priority(self, severity: Severity) -> int:
        """Convert severity to priority (1=highest)."""
        mapping = {
            Severity.CRITICAL: 1,
            Severity.HIGH: 2,
            Severity.MEDIUM: 3,
            Severity.LOW: 4,
            Severity.INFO: 5,
        }
        return mapping.get(severity, 3)

    def _generate_description(
        self, category: IssueCategory, severity: Severity, issues: List[Issue]
    ) -> str:
        """Generate task description."""
        descriptions = {
            IssueCategory.SECURITY: f"Address {len(issues)} security issues with {severity.value} severity. These may expose vulnerabilities.",
            IssueCategory.PERFORMANCE: f"Optimize {len(issues)} performance bottlenecks. Expected improvement: reduced latency/resource usage.",
            IssueCategory.MAINTAINABILITY: f"Refactor {len(issues)} maintainability issues to improve code readability and reduce technical debt.",
            IssueCategory.RELIABILITY: f"Fix {len(issues)} reliability issues to prevent runtime errors and improve stability.",
            IssueCategory.BEST_PRACTICE: f"Apply {len(issues)} best practice improvements for cleaner, more idiomatic code.",
            IssueCategory.STYLE: f"Correct {len(issues)} style inconsistencies to ensure uniform code formatting.",
        }
        return descriptions.get(category, f"Fix {len(issues)} {category.value} issues.")

    def _generate_steps(
        self, category: IssueCategory, severity: Severity, issues: List[Issue]
    ) -> List[str]:
        """Generate step-by-step instructions."""
        steps = [f"Review {len(issues)} identified {category.value} issues"]

        if category == IssueCategory.SECURITY:
            steps.extend([
                "Identify data flow and attack vectors",
                "Apply security patches (input validation, sanitization)",
                "Run security tests to verify fixes",
            ])
        elif category == IssueCategory.PERFORMANCE:
            steps.extend([
                "Profile affected code sections",
                "Implement optimizations (caching, algorithm improvements)",
                "Benchmark before and after changes",
            ])
        elif category == IssueCategory.MAINTAINABILITY:
            steps.extend([
                "Extract complex logic into smaller functions",
                "Add inline documentation where missing",
                "Remove dead code and simplify conditionals",
            ])
        else:
            steps.extend([
                "Locate all occurrences in affected files",
                "Apply suggested fixes or refactor accordingly",
                "Run tests to ensure no regressions",
            ])

        return steps

    def _generate_plan_description(self, result: AnalysisResult) -> str:
        """Generate overall plan description."""
        summary = result.summary
        return (
            f"Analysis found {summary.total_issues} issues across {summary.total_files} files. "
            f"Critical: {summary.issues_by_severity.get(Severity.CRITICAL, 0)}, "
            f"High: {summary.issues_by_severity.get(Severity.HIGH, 0)}, "
            f"Medium: {summary.issues_by_severity.get(Severity.MEDIUM, 0)}. "
            "Follow tasks in priority order for maximum impact."
        )

    def _calculate_total_effort(self, tasks: List[OptimizationTask]) -> str:
        """Calculate total estimated effort."""
        if not tasks:
            return "0min"

        # Simple heuristic
        critical = sum(1 for t in tasks if t.severity == Severity.CRITICAL)
        high = sum(1 for t in tasks if t.severity == Severity.HIGH)
        medium = sum(1 for t in tasks if t.severity == Severity.MEDIUM)
        low = sum(1 for t in tasks if t.severity in (Severity.LOW, Severity.INFO))

        total_hours = critical * 6 + high * 3 + medium * 1 + low * 0.25

        if total_hours >= 8:
            return f"{total_hours / 8:.1f}d"
        elif total_hours >= 1:
            return f"{total_hours:.1f}h"
        else:
            return f"{int(total_hours * 60)}min"
