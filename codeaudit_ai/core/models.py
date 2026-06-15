"""Data models for CodeAudit-AI."""

from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Issue severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class IssueCategory(str, Enum):
    """Issue categories."""

    SECURITY = "security"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"
    RELIABILITY = "reliability"
    STYLE = "style"
    BEST_PRACTICE = "best_practice"


class Issue(BaseModel):
    """Represents a single code issue."""

    rule_id: str = Field(..., description="Unique rule identifier")
    title: str = Field(..., description="Issue title")
    description: str = Field(..., description="Detailed description")
    severity: Severity = Field(..., description="Issue severity")
    category: IssueCategory = Field(..., description="Issue category")
    file_path: Path = Field(..., description="File containing the issue")
    line_start: int = Field(..., description="Starting line number")
    line_end: Optional[int] = Field(None, description="Ending line number")
    column_start: Optional[int] = Field(None, description="Starting column")
    column_end: Optional[int] = Field(None, description="Ending column")
    snippet: Optional[str] = Field(None, description="Code snippet")
    suggestion: Optional[str] = Field(None, description="Suggested fix")
    effort_estimate: Optional[str] = Field(
        None, description="Estimated effort to fix (e.g., '5min', '2h')"
    )
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class FileResult(BaseModel):
    """Analysis result for a single file."""

    file_path: Path = Field(..., description="Analyzed file path")
    language: str = Field(..., description="Detected programming language")
    issues: List[Issue] = Field(default_factory=list, description="Found issues")
    lines_of_code: int = Field(0, description="Total lines of code")
    analyzed: bool = Field(True, description="Whether the file was successfully analyzed")
    error: Optional[str] = Field(None, description="Error message if analysis failed")


class AnalysisSummary(BaseModel):
    """Summary of the entire analysis."""

    total_files: int = Field(0, description="Total files analyzed")
    total_issues: int = Field(0, description="Total issues found")
    issues_by_severity: Dict[Severity, int] = Field(
        default_factory=dict, description="Issues grouped by severity"
    )
    issues_by_category: Dict[IssueCategory, int] = Field(
        default_factory=dict, description="Issues grouped by category"
    )
    total_lines: int = Field(0, description="Total lines of code analyzed")
    duration_seconds: float = Field(0.0, description="Analysis duration")


class AnalysisResult(BaseModel):
    """Complete analysis result."""

    project_path: Path = Field(..., description="Analyzed project path")
    file_results: List[FileResult] = Field(default_factory=list, description="Per-file results")
    summary: AnalysisSummary = Field(..., description="Analysis summary")
    optimization_plan: Optional["OptimizationPlan"] = Field(
        None, description="Generated optimization plan"
    )


class OptimizationTask(BaseModel):
    """A single optimization task."""

    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Task description")
    priority: int = Field(..., ge=1, le=5, description="Priority 1-5 (1=highest)")
    severity: Severity = Field(..., description="Associated severity")
    category: IssueCategory = Field(..., description="Associated category")
    affected_files: List[Path] = Field(default_factory=list, description="Files to modify")
    estimated_effort: str = Field(..., description="Estimated effort")
    related_issues: List[str] = Field(default_factory=list, description="Related issue rule IDs")
    steps: List[str] = Field(default_factory=list, description="Step-by-step instructions")


class OptimizationPlan(BaseModel):
    """Generated optimization plan."""

    title: str = Field(..., description="Plan title")
    description: str = Field(..., description="Plan description")
    tasks: List[OptimizationTask] = Field(default_factory=list, description="Optimization tasks")
    total_estimated_effort: str = Field(..., description="Total estimated effort")
    critical_count: int = Field(0, description="Number of critical tasks")
    high_count: int = Field(0, description="Number of high priority tasks")


class RuleConfig(BaseModel):
    """Configuration for a single rule."""

    id: str = Field(..., description="Rule identifier")
    enabled: bool = Field(True, description="Whether the rule is enabled")
    severity: Optional[Severity] = Field(None, description="Override severity")
    exclude_patterns: List[str] = Field(default_factory=list, description="Patterns to exclude")
    custom_config: Dict[str, Any] = Field(default_factory=dict, description="Rule-specific config")


class Config(BaseModel):
    """Tool configuration."""

    rules: List[RuleConfig] = Field(default_factory=list, description="Rule configurations")
    exclude_patterns: List[str] = Field(
        default_factory=lambda: [
            "*.min.js",
            "*.min.css",
            "vendor/",
            "node_modules/",
            "__pycache__/",
            "*.pyc",
            ".git/",
            ".venv/",
            "venv/",
            "dist/",
            "build/",
        ],
        description="Global exclude patterns",
    )
    include_patterns: List[str] = Field(
        default_factory=lambda: ["*.py", "*.js", "*.ts", "*.go", "*.rs", "*.java"],
        description="File patterns to include",
    )
    max_file_size_kb: int = Field(500, description="Maximum file size to analyze")
    output_format: str = Field("rich", description="Default output format")
    enable_llm: bool = Field(False, description="Enable LLM enhancement")
    llm_provider: Optional[str] = Field(None, description="LLM provider")
    llm_model: Optional[str] = Field(None, description="LLM model name")
