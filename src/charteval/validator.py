"""Independent task validator: verifies image integrity and ground-truth derivation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from .schemas import ChartFamily, TaskSpec, ValidationResult


def _recompute_ground_truth(task: TaskSpec) -> float | str | bool:
    """Independently recompute ground truth solely from underlying_data."""
    data = task.underlying_data
    if task.family == ChartFamily.UNLABELED_BAR_COMPARE:
        labels: list[str] = data["labels"]
        values: list[float] = data["values"]
        a, b = data["pair"]
        return round(float(abs(values[labels.index(a)] - values[labels.index(b)])), 1)

    if task.family == ChartFamily.DUAL_AXIS_CROSSOVER:
        x_labels: list[str] = data["x_labels"]
        right_vals: list[float] = data["right_vals"]
        peak_idx = int(np.argmax(right_vals))
        return x_labels[peak_idx]

    if task.family == ChartFamily.STACKED_BAR_COMPOSITION:
        labels = data["labels"]
        target_cat = data["target_category"]
        target_series = data["target_series"]
        return float(data["series"][target_series][labels.index(target_cat)])

    if task.family == ChartFamily.TRUNCATED_AXIS_TRAP:
        vals = data["values"]
        ratio = float(max(vals)) / float(min(vals))
        return bool(ratio > 1.5)

    if task.family == ChartFamily.LOG_SCALE_TREND:
        x_labels = data["x_labels"]
        vals = data["values"]
        return float(vals[x_labels.index(data["target"])])

    if task.family == ChartFamily.MULTI_SERIES_CROSSING:
        x_labels = data["x_labels"]
        idx = x_labels.index(data["target_x"])
        series: dict[str, list[float]] = data["series"]
        return max(series.keys(), key=lambda name: series[name][idx])

    raise ValueError(f"Unsupported family: {task.family}")


def validate_task(task: TaskSpec) -> ValidationResult:
    """Run all programmatic and visual sanity checks on a generated TaskSpec."""
    errors: list[str] = []
    checks: dict[str, bool] = {}

    img_path = Path(task.image_path)
    checks["image_exists"] = img_path.is_file() and img_path.stat().st_size > 1024
    if not checks["image_exists"]:
        errors.append(f"Image missing or too small: {img_path}")

    checks["image_readable_nonblank"] = False
    if checks["image_exists"]:
        try:
            with Image.open(img_path) as im:
                rgb = im.convert("RGB")
                w, h = rgb.size
                arr = np.asarray(rgb, dtype=np.float32)
                std = float(np.std(arr))
                if w >= 400 and h >= 250 and std > 5.0:
                    checks["image_readable_nonblank"] = True
                else:
                    errors.append(f"Image dimensions ({w}x{h}) or variance ({std:.2f}) too low.")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Failed to open image: {exc}")

    checks["question_nonempty"] = bool(task.question.strip()) and len(task.question) >= 20
    if not checks["question_nonempty"]:
        errors.append("Question is empty or too short.")

    try:
        recomputed = _recompute_ground_truth(task)
        checks["ground_truth_consistent"] = recomputed == task.ground_truth
        if not checks["ground_truth_consistent"]:
            errors.append(f"Ground truth mismatch: expected {recomputed}, got {task.ground_truth}")
    except Exception as exc:  # noqa: BLE001
        checks["ground_truth_consistent"] = False
        errors.append(f"Failed to recompute ground truth: {exc}")

    return ValidationResult(
        task_id=task.task_id,
        passed=all(checks.values()),
        checks=checks,
        errors=errors,
    )
