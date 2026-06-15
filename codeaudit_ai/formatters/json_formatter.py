"""JSON output formatter."""

import json
from pathlib import Path
from typing import Any, Dict

from codeaudit_ai.core.models import AnalysisResult
from codeaudit_ai.formatters.base import BaseFormatter


class JSONFormatter(BaseFormatter):
    """JSON output formatter for programmatic consumption."""

    def format(self, result: AnalysisResult) -> str:
        """Format result as JSON string."""
        data = self._to_dict(result)
        return json.dumps(data, indent=2, default=str)

    def format_to_file(self, result: AnalysisResult, output_path: Path) -> None:
        """Write JSON to file."""
        data = self._to_dict(result)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def _to_dict(self, result: AnalysisResult) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "project_path": str(result.project_path),
            "summary": {
                "total_files": result.summary.total_files,
                "total_issues": result.summary.total_issues,
                "total_lines": result.summary.total_lines,
                "duration_seconds": result.summary.duration_seconds,
                "issues_by_severity": {
                    k.value: v for k, v in result.summary.issues_by_severity.items()
                },
                "issues_by_category": {
                    k.value: v for k, v in result.summary.issues_by_category.items()
                },
            },
            "files": [
                {
                    "path": str(r.file_path),
                    "language": r.language,
                    "lines_of_code": r.lines_of_code,
                    "analyzed": r.analyzed,
                    "error": r.error,
                    "issues": [
                        {
                            "rule_id": i.rule_id,
                            "title": i.title,
                            "description": i.description,
                            "severity": i.severity.value,
                            "category": i.category.value,
                            "line": i.line_start,
                            "snippet": i.snippet,
                            "suggestion": i.suggestion,
                            "effort_estimate": i.effort_estimate,
                        }
                        for i in r.issues
                    ],
                }
                for r in result.file_results
            ],
            "optimization_plan": self._plan_to_dict(result.optimization_plan)
            if result.optimization_plan
            else None,
        }

    def _plan_to_dict(self, plan) -> Dict[str, Any]:
        """Convert optimization plan to dictionary."""
        return {
            "title": plan.title,
            "description": plan.description,
            "total_estimated_effort": plan.total_estimated_effort,
            "critical_count": plan.critical_count,
            "high_count": plan.high_count,
            "tasks": [
                {
                    "title": t.title,
                    "description": t.description,
                    "priority": t.priority,
                    "severity": t.severity.value,
                    "category": t.category.value,
                    "estimated_effort": t.estimated_effort,
                    "steps": t.steps,
                    "related_issues": t.related_issues,
                }
                for t in plan.tasks
            ],
        }
