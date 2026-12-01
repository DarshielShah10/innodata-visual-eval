"""Data schemas for synthetic visual chart tasks, validation, and evaluation."""

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChartFamily(str, Enum):
    """Supported synthetic chart task families."""

    UNLABELED_BAR_COMPARE = "unlabeled_bar_compare"
    DUAL_AXIS_CROSSOVER = "dual_axis_crossover"
    STACKED_BAR_COMPOSITION = "stacked_bar_composition"
    TRUNCATED_AXIS_TRAP = "truncated_axis_trap"
    LOG_SCALE_TREND = "log_scale_trend"
    MULTI_SERIES_CROSSING = "multi_series_crossing"


class Difficulty(str, Enum):
    """Controlled visual difficulty tiers."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class AnswerType(str, Enum):
    """Expected answer format for deterministic scoring."""

    NUMERIC = "numeric"
    CATEGORY = "category"
    BOOLEAN = "boolean"


class TaskSpec(BaseModel):
    """A single generated visual evaluation task with verifiable ground truth."""

    task_id: str
    seed: int
    family: ChartFamily
    difficulty: Difficulty
    domain: Literal["financial", "clinical"]
    image_path: str
    question: str
    answer_type: AnswerType
    ground_truth: float | str | bool
    tolerance: float = Field(
        default=0.0,
        description="Allowed absolute tolerance for numeric answers (0.0 for exact).",
    )
    rel_tolerance: float = Field(
        default=0.0,
        description="Allowed relative tolerance for numeric answers (e.g. 0.08 = 8%).",
    )
    underlying_data: dict[str, Any] = Field(
        description="Exact raw data used to render the chart and derive ground_truth."
    )
    visual_knobs: dict[str, Any] = Field(
        default_factory=dict,
        description="Visual variation parameters (gridlines, rotation, noise, etc.).",
    )


class ValidationResult(BaseModel):
    """Result of independent programmatic and image-level task validation."""

    task_id: str
    passed: bool
    checks: dict[str, bool]
    errors: list[str] = Field(default_factory=list)


class EvalResult(BaseModel):
    """Result of evaluating one multimodal model on one task."""

    task_id: str
    family: ChartFamily
    difficulty: Difficulty
    model_name: str
    raw_response: str
    parsed_answer: float | str | bool | None
    ground_truth: float | str | bool
    is_correct: bool
    error_reason: str | None = None
    latency_ms: float = 0.0
