"""Rich terminal formatter with beautiful output."""

import json
from pathlib import Path
from typing import Any, Dict

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from codeaudit_ai.core.models import AnalysisResult, Issue, Severity
from codeaudit_ai.formatters.base import BaseFormatter


class RichFormatter(BaseFormatter):
    """Beautiful terminal output formatter."""

    SEVERITY_COLORS = {
        Severity.CRITICAL: "bold red",
        Severity.HIGH: "red",
        Severity.MEDIUM: "yellow",
        Severity.LOW: "blue",
        Severity.INFO: "dim",
    }

    SEVERITY_ICONS = {
        Severity.CRITICAL: "🔴",
        Severity.HIGH: "🟠",
        Severity.MEDIUM: "🟡",
        Severity.LOW: "🔵",
        Severity.INFO: "⚪",
    }

    def __init__(self, console: Console = None):
        self.console = console or Console()

    def format(self, result: AnalysisResult) -> str:
        """Format result for terminal display."""
        self._print_header(result)
        self._print_summary(result)
        self._print_issues(result)
        if result.optimization_plan:
            self._print_optimization_plan(result)
        self._print_footer(result)
        return ""

    def _print_header(self, result: AnalysisResult) -> None:
        """Print analysis header."""
        self.console.print()
        self.console.print(
            Panel.fit(
                "[bold cyan]🔍 CodeAudit-AI[/bold cyan]\n"
                "[dim]AI-powered code audit & optimization plan generator[/dim]",
                border_style="cyan",
            )
        )
        self.console.print(f"[dim]Project:[/dim] {result.project_path}")
        self.console.print()

    def _print_summary(self, result: AnalysisResult) -> None:
        """Print analysis summary."""
        summary = result.summary

        table = Table(title="📊 Analysis Summary", box=box.ROUNDED)
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")

        table.add_row("Total Files", str(summary.total_files))
        table.add_row("Total Lines", f"{summary.total_lines:,}")
        table.add_row("Total Issues", str(summary.total_issues))
        table.add_row("Duration", f"{summary.duration_seconds}s")

        self.console.print(table)

        # Severity breakdown
        if summary.issues_by_severity:
            self.console.print()
            sev_table = Table(title="Issues by Severity", box=box.SIMPLE)
            sev_table.add_column("Severity", style="bold")
            sev_table.add_column("Count", justify="right")

            for severity in [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO]:
                count = summary.issues_by_severity.get(severity, 0)
                if count > 0:
                    icon = self.SEVERITY_ICONS[severity]
                    color = self.SEVERITY_COLORS[severity]
                    sev_table.add_row(f"[{color}]{icon} {severity.value.upper()}[/{color}]", str(count))

            self.console.print(sev_table)

    def _print_issues(self, result: AnalysisResult) -> None:
        """Print found issues."""
        if not result.file_results:
            return

        self.console.print()
        self.console.print("[bold]📋 Detailed Findings[/bold]")
        self.console.print()

        for file_result in result.file_results:
            if not file_result.issues:
                continue

            # File header
            rel_path = file_result.file_path.relative_to(result.project_path)
            self.console.print(f"[bold blue]📄 {rel_path}[/bold blue] [dim]({file_result.language})[/dim]")

            for issue in file_result.issues:
                icon = self.SEVERITY_ICONS[issue.severity]
                color = self.SEVERITY_COLORS[issue.severity]

                self.console.print(
                    f"  [{color}]{icon} {issue.severity.value.upper()} {issue.title}[/{color}] "
                    f"[dim]line {issue.line_start}[/dim]"
                )
                self.console.print(f"     [dim]{issue.description}[/dim]")

                if issue.snippet:
                    snippet = issue.snippet[:80] + "..." if len(issue.snippet) > 80 else issue.snippet
                    self.console.print(f"     [yellow]→[/yellow] [dim]`{snippet}`[/dim]")

                if issue.suggestion:
                    self.console.print(f"     [green]💡[/green] [dim]{issue.suggestion}[/dim]")

                self.console.print()

    def _print_optimization_plan(self, result: AnalysisResult) -> None:
        """Print optimization plan."""
        plan = result.optimization_plan

        self.console.print()
        self.console.print(
            Panel.fit(
                f"[bold green]🚀 Optimization Plan[/bold green]\n"
                f"[dim]{plan.description}[/dim]\n"
                f"Total Effort: [bold]{plan.total_estimated_effort}[/bold] | "
                f"Critical: {plan.critical_count} | High: {plan.high_count}",
                border_style="green",
            )
        )

        for i, task in enumerate(plan.tasks[:10], 1):  # Show top 10
            icon = self.SEVERITY_ICONS[task.severity]
            color = self.SEVERITY_COLORS[task.severity]

            self.console.print(
                f"\n[{color}]{icon} Task #{i}: {task.title}[/{color}]"
            )
            self.console.print(f"   [dim]{task.description}[/dim]")
            self.console.print(f"   [yellow]⏱[/yellow] Estimated: {task.estimated_effort}")

            if task.steps:
                self.console.print("   [cyan]Steps:[/cyan]")
                for step in task.steps:
                    self.console.print(f"     • {step}")

    def _print_footer(self, result: AnalysisResult) -> None:
        """Print footer."""
        self.console.print()
        if result.summary.total_issues == 0:
            self.console.print("[bold green]✅ No issues found! Great job![/bold green]")
        else:
            self.console.print(
                f"[bold]Found {result.summary.total_issues} issues. "
                f"Run with --plan to see optimization recommendations.[/bold]"
            )
        self.console.print()

    def format_to_file(self, result: AnalysisResult, output_path: Path) -> None:
        """Not applicable for terminal formatter."""
        pass
