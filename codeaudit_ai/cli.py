"""Command-line interface for CodeAudit-AI."""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console

from codeaudit_ai.core.analyzer import CodeAnalyzer
from codeaudit_ai.core.models import Config
from codeaudit_ai.core.planner import OptimizationPlanner
from codeaudit_ai.formatters.json_formatter import JSONFormatter
from codeaudit_ai.formatters.rich_formatter import RichFormatter


console = Console()


@click.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path), default=Path("."))
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["rich", "json", "sarif"], case_sensitive=False),
    default="rich",
    help="Output format",
)
@click.option("--output", "-o", type=click.Path(path_type=Path), help="Output file path")
@click.option("--plan", is_flag=True, help="Generate optimization plan")
@click.option("--config", type=click.Path(exists=True, path_type=Path), help="Config file path")
@click.option("--severity", type=click.Choice(["critical", "high", "medium", "low", "info"]), help="Minimum severity to report")
@click.option("--exclude", multiple=True, help="Additional exclude patterns")
@click.option("--include", multiple=True, help="Additional include patterns")
@click.option("--no-color", is_flag=True, help="Disable colored output")
@click.version_option(version="1.0.0", prog_name="codeaudit")
def main(
    path: Path,
    output_format: str,
    output: Optional[Path],
    plan: bool,
    config: Optional[Path],
    severity: Optional[str],
    exclude: tuple,
    include: tuple,
    no_color: bool,
) -> None:
    """
    CodeAudit-AI: AI-powered code audit and optimization plan generator.

    Analyze your codebase for security vulnerabilities, performance issues,
    maintainability problems, and more.

    \b
    Examples:
        codeaudit .                          # Analyze current directory
        codeaudit /path/to/project --plan    # Analyze and generate optimization plan
        codeaudit . --format json -o report.json
        codeaudit . --severity high          # Only show high and critical issues
    """
    try:
        # Load configuration
        tool_config = Config()
        if config:
            # TODO: Load from YAML/JSON config file
            pass

        if exclude:
            tool_config.exclude_patterns.extend(exclude)
        if include:
            tool_config.include_patterns.extend(include)

        # Run analysis
        console.print("[cyan]🔍 Analyzing codebase...[/cyan]")
        analyzer = CodeAnalyzer(tool_config)
        result = analyzer.analyze(path)

        # Generate optimization plan if requested
        if plan:
            console.print("[cyan]🚀 Generating optimization plan...[/cyan]")
            planner = OptimizationPlanner()
            result.optimization_plan = planner.generate_plan(result)

        # Filter by severity if specified
        if severity:
            severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
            min_level = severity_order.get(severity, 4)
            for file_result in result.file_results:
                file_result.issues = [
                    i for i in file_result.issues
                    if severity_order.get(i.severity.value, 5) <= min_level
                ]
            # Recalculate summary
            result.summary.total_issues = sum(len(r.issues) for r in result.file_results)

        # Format and output
        if output_format == "json":
            formatter = JSONFormatter()
            output_text = formatter.format(result)
            if output:
                output.write_text(output_text, encoding="utf-8")
                console.print(f"[green]✅ Report saved to {output}[/green]")
            else:
                print(output_text)
        else:
            formatter = RichFormatter(console=console)
            formatter.format(result)

            if output:
                # Also save JSON when output is specified with rich format
                json_formatter = JSONFormatter()
                json_formatter.format_to_file(result, output)
                console.print(f"[green]✅ JSON report saved to {output}[/green]")

        # Exit with error code if critical/high issues found
        critical_high = result.summary.issues_by_severity.get("critical", 0) + result.summary.issues_by_severity.get("high", 0)
        if critical_high > 0:
            sys.exit(1)

    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️ Analysis interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        sys.exit(2)


if __name__ == "__main__":
    main()
