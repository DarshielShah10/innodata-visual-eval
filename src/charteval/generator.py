"""Deterministic synthetic chart & Q&A generator with zero OCR shortcuts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .schemas import AnswerType, ChartFamily, Difficulty, TaskSpec

_FINANCIAL_CATEGORIES = [
    "Q1-24", "Q2-24", "Q3-24", "Q4-24",
    "Q1-25", "Q2-25", "Q3-25", "Q4-25",
    "North", "South", "East", "West", "EMEA", "APAC",
]

_CLINICAL_CATEGORIES = [
    "Ward A", "Ward B", "Ward C", "Ward D",
    "ICU-1", "ICU-2", "ER-Fast", "Cardio",
    "Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6",
]

_COLORBLIND_SAFE = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
]


def _pick_labels(rng: np.random.Generator, domain: str, count: int) -> list[str]:
    pool = _FINANCIAL_CATEGORIES if domain == "financial" else _CLINICAL_CATEGORIES
    if count <= 6 and "Q1-24" in pool:
        # Use contiguous quarters/days when appropriate, or sample distinct units
        start = int(rng.integers(0, len(pool) - count + 1))
        return pool[start : start + count]
    idx = rng.choice(len(pool), size=count, replace=False)
    return [pool[int(i)] for i in sorted(idx)]


def _apply_style(
    ax: plt.Axes,
    difficulty: Difficulty,
    rotate_x: bool = False,
) -> dict[str, Any]:
    """Apply difficulty-controlled visual styling without printing value labels."""
    if difficulty == Difficulty.EASY:
        ax.grid(True, axis="y", linestyle="-", alpha=0.45, color="#888888")
        rot = 0
        dpi = 150
    elif difficulty == Difficulty.MEDIUM:
        ax.grid(True, axis="y", linestyle="--", alpha=0.32, color="#999999")
        rot = 35 if rotate_x else 0
        dpi = 140
    else:  # HARD
        ax.grid(True, axis="y", linestyle=":", alpha=0.22, color="#aaaaaa")
        rot = 55 if rotate_x else 25
        dpi = 130

    if rot:
        ax.tick_params(axis="x", rotation=rot)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return {"grid_alpha": 0.45 if difficulty == Difficulty.EASY else (0.32 if difficulty == Difficulty.MEDIUM else 0.22), "x_rotation": rot, "dpi": dpi}


def _gen_unlabeled_bar_compare(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    n_bars = {Difficulty.EASY: 4, Difficulty.MEDIUM: 6, Difficulty.HARD: 8}[difficulty]
    labels = _pick_labels(rng, domain, n_bars)

    # Generate distinct values with guaranteed minimum margin so max/second-max is unambiguous
    values = np.sort(rng.integers(15, 95, size=n_bars)).astype(float)
    for i in range(1, len(values)):
        if values[i] - values[i - 1] < 5:
            values[i] = values[i - 1] + 5
    rng.shuffle(values)

    idx_a, idx_b = rng.choice(n_bars, size=2, replace=False)
    label_a, label_b = labels[int(idx_a)], labels[int(idx_b)]
    diff_val = round(float(abs(values[int(idx_a)] - values[int(idx_b)])), 1)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    colors = [_COLORBLIND_SAFE[0]] * n_bars
    if difficulty == Difficulty.HARD:
        colors = [_COLORBLIND_SAFE[i % len(_COLORBLIND_SAFE)] for i in range(n_bars)]
    ax.bar(labels, values, color=colors, edgecolor="#222222", linewidth=0.7)
    ax.set_ylim(0, float(np.max(values)) * 1.15)
    metric = "Operating Margin ($M)" if domain == "financial" else "Patient Recovery Index"
    ax.set_ylabel(metric)
    ax.set_title(f"{'Quarterly ' + metric if domain == 'financial' else 'Unit ' + metric} (Unlabeled)")
    knobs = _apply_style(ax, difficulty, rotate_x=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    question = (
        f"Looking at the bar chart, what is the absolute difference between "
        f"'{label_a}' and '{label_b}'? Reply with a single number only."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.UNLABELED_BAR_COMPARE,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.NUMERIC,
        ground_truth=diff_val,
        tolerance=4.0 if difficulty == Difficulty.EASY else (3.5 if difficulty == Difficulty.MEDIUM else 3.0),
        rel_tolerance=0.10 if difficulty == Difficulty.EASY else 0.06,
        underlying_data={"labels": labels, "values": values.tolist(), "pair": [label_a, label_b]},
        visual_knobs=knobs,
    )


def _gen_dual_axis_crossover(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    n_pts = {Difficulty.EASY: 5, Difficulty.MEDIUM: 7, Difficulty.HARD: 9}[difficulty]
    x_labels = [f"T{i+1}" for i in range(n_pts)]
    x = np.arange(n_pts)

    # Left axis: e.g. 100..500; Right axis: e.g. 2.0..10.0
    left_vals = np.round(rng.uniform(120, 480, size=n_pts), 1)
    right_vals = np.round(rng.uniform(2.0, 9.5, size=n_pts), 2)

    # Ensure unique peak on right axis with clear margin
    peak_idx = int(rng.integers(0, n_pts))
    right_vals[peak_idx] = float(np.max(right_vals)) + 1.2
    right_label = "Churn Rate (%)" if domain == "financial" else "Lactate (mmol/L)"
    left_label = "Active Accounts (k)" if domain == "financial" else "Systolic BP (mmHg)"

    fig, ax1 = plt.subplots(figsize=(8.2, 4.8))
    ax2 = ax1.twinx()

    c1, c2 = _COLORBLIND_SAFE[0], _COLORBLIND_SAFE[3]
    l1 = ax1.plot(x, left_vals, color=c1, marker="o", linewidth=2.2, label=left_label)
    l2 = ax2.plot(x, right_vals, color=c2, marker="s", linestyle="--", linewidth=2.2, label=right_label)

    ax1.set_xticks(x)
    ax1.set_xticklabels(x_labels)
    ax1.set_ylabel(left_label, color=c1)
    ax2.set_ylabel(right_label, color=c2)
    ax1.tick_params(axis="y", labelcolor=c1)
    ax2.tick_params(axis="y", labelcolor=c2)

    lines = l1 + l2
    ax1.legend(lines, [l.get_label() for l in lines], loc="upper left", frameon=True)
    ax1.set_title(f"{left_label} vs {right_label}")
    knobs = _apply_style(ax1, difficulty, rotate_x=False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    target_label = x_labels[peak_idx]
    question = (
        f"Using the right-hand y-axis ({right_label}), at which time point (T1..T{n_pts}) "
        f"does {right_label} reach its highest value? Reply with the time point label only (e.g., T3)."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.DUAL_AXIS_CROSSOVER,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.CATEGORY,
        ground_truth=target_label,
        underlying_data={
            "x_labels": x_labels,
            "left_label": left_label,
            "left_vals": left_vals.tolist(),
            "right_label": right_label,
            "right_vals": right_vals.tolist(),
        },
        visual_knobs=knobs,
    )


def _gen_stacked_bar_composition(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    n_cats = {Difficulty.EASY: 4, Difficulty.MEDIUM: 5, Difficulty.HARD: 6}[difficulty]
    labels = _pick_labels(rng, domain, n_cats)
    s1_name, s2_name, s3_name = (
        ("Cloud", "Licenses", "Services")
        if domain == "financial"
        else ("Mild", "Moderate", "Severe")
    )

    s1 = rng.integers(15, 40, size=n_cats).astype(float)
    s2 = rng.integers(15, 45, size=n_cats).astype(float)
    s3 = rng.integers(10, 35, size=n_cats).astype(float)

    # Pick target category for middle segment s2 (classic VLM mistake: reading top edge s1+s2 instead of s2)
    target_idx = int(rng.integers(0, n_cats))
    target_cat = labels[target_idx]
    gt_val = float(s2[target_idx])

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, s1, label=s1_name, color=_COLORBLIND_SAFE[0])
    ax.bar(labels, s2, bottom=s1, label=s2_name, color=_COLORBLIND_SAFE[1])
    ax.bar(labels, s3, bottom=s1 + s2, label=s3_name, color=_COLORBLIND_SAFE[2])

    ax.set_ylabel("Amount ($M)" if domain == "financial" else "Case Count")
    ax.set_title(f"Composition by {s1_name}, {s2_name}, and {s3_name}")
    ax.legend(loc="upper right")
    knobs = _apply_style(ax, difficulty, rotate_x=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    question = (
        f"In the stacked bar chart, what is the value of ONLY the '{s2_name}' segment "
        f"(middle layer) for '{target_cat}'? Reply with a single number only."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.STACKED_BAR_COMPOSITION,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.NUMERIC,
        ground_truth=gt_val,
        tolerance=4.0 if difficulty == Difficulty.EASY else 3.5,
        rel_tolerance=0.12 if difficulty == Difficulty.EASY else 0.07,
        underlying_data={
            "labels": labels,
            "series": {s1_name: s1.tolist(), s2_name: s2.tolist(), s3_name: s3.tolist()},
            "target_category": target_cat,
            "target_series": s2_name,
        },
        visual_knobs=knobs,
    )


def _gen_truncated_axis_trap(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    labels = _pick_labels(rng, domain, 4)
    base = float(rng.integers(80, 92))
    # Values are close numerically (e.g., 84 vs 91), but truncated y-axis makes one look 3x taller
    vals = np.array([base, base + 2.0, base + 5.0, base + 7.5])
    rng.shuffle(vals)

    min_idx = int(np.argmin(vals))
    max_idx = int(np.argmax(vals))
    ratio = round(float(vals[max_idx] / vals[min_idx]), 2)
    # Visual ratio appears > 2x, true ratio is ~1.08; ask boolean whether max is more than 1.5x min
    is_more_than_1_5x = bool(ratio > 1.5)  # Always False by construction, testing visual vs scale reading!

    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.bar(labels, vals, color=_COLORBLIND_SAFE[4], edgecolor="#222222", linewidth=0.7)
    y_min = base - 2.0
    y_max = base + 9.0
    ax.set_ylim(y_min, y_max)
    ax.set_ylabel("Customer Trust Score (%)" if domain == "financial" else "Oxygen Saturation SpO2 (%)")
    ax.set_title("Performance Comparison (Note Y-Axis Scale)")
    knobs = _apply_style(ax, difficulty, rotate_x=False)
    knobs["y_axis_truncated_at"] = y_min
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    question = (
        f"Based on the actual numeric values on the y-axis, is the value for '{labels[max_idx]}' "
        f"more than 1.5 times the value for '{labels[min_idx]}'? Reply with 'Yes' or 'No' only."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.TRUNCATED_AXIS_TRAP,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.BOOLEAN,
        ground_truth=is_more_than_1_5x,
        underlying_data={
            "labels": labels,
            "values": vals.tolist(),
            "y_lim": [y_min, y_max],
            "true_ratio": ratio,
        },
        visual_knobs=knobs,
    )


def _gen_log_scale_trend(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    n_pts = {Difficulty.EASY: 5, Difficulty.MEDIUM: 6, Difficulty.HARD: 7}[difficulty]
    x = np.arange(1, n_pts + 1)
    x_labels = [f"W{i}" for i in x]

    # Exponential growth on log10 scale: 10^1 .. 10^4
    exponents = np.linspace(1.2, 3.8, n_pts) + rng.uniform(-0.15, 0.15, size=n_pts)
    y_vals = np.round(10 ** exponents, 1)
    target_idx = int(rng.integers(1, n_pts - 1))
    gt_val = float(y_vals[target_idx])

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(x, y_vals, marker="o", color=_COLORBLIND_SAFE[2], linewidth=2.2)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels)
    ax.set_ylabel("Transaction Volume (log scale)" if domain == "financial" else "Viral Load Copies/mL (log scale)")
    ax.set_title("Log-Scale Trajectory")
    knobs = _apply_style(ax, difficulty, rotate_x=False)
    knobs["y_scale"] = "log10"
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    question = (
        f"On this logarithmic y-axis chart, approximately what is the value at '{x_labels[target_idx]}'? "
        f"Reply with a single number only."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.LOG_SCALE_TREND,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.NUMERIC,
        ground_truth=gt_val,
        tolerance=0.0,
        rel_tolerance=0.22 if difficulty == Difficulty.EASY else (0.15 if difficulty == Difficulty.MEDIUM else 0.10),
        underlying_data={"x_labels": x_labels, "values": y_vals.tolist(), "target": x_labels[target_idx]},
        visual_knobs=knobs,
    )


def _gen_multi_series_crossing(
    rng: np.random.Generator,
    difficulty: Difficulty,
    domain: str,
    out_path: Path,
    seed: int,
) -> TaskSpec:
    n_series = {Difficulty.EASY: 3, Difficulty.MEDIUM: 3, Difficulty.HARD: 4}[difficulty]
    n_pts = {Difficulty.EASY: 5, Difficulty.MEDIUM: 7, Difficulty.HARD: 8}[difficulty]
    x = np.arange(n_pts)
    x_labels = [f"M{i+1}" for i in range(n_pts)]
    series_names = (
        ["Alpha", "Beta", "Gamma", "Delta"][:n_series]
        if domain == "financial"
        else ["Cohort A", "Cohort B", "Cohort C", "Cohort D"][:n_series]
    )
    markers = ["o", "s", "^", "D"]
    linestyles = ["-", "--", "-.", ":"]

    # Create crossing trajectories
    series_data: dict[str, list[float]] = {}
    for idx, name in enumerate(series_names):
        base_slope = rng.uniform(-6.0, 6.0)
        start_val = rng.uniform(35.0, 65.0)
        noise = rng.uniform(-8.0, 8.0, size=n_pts)
        vals = np.clip(start_val + base_slope * x + noise, 10.0, 95.0)
        series_data[name] = np.round(vals, 1).tolist()

    target_idx = int(rng.integers(1, n_pts - 1))
    target_x = x_labels[target_idx]
    # Enforce unambiguous gap between #1 and #2 at target_idx
    at_target = [(name, series_data[name][target_idx]) for name in series_names]
    at_target.sort(key=lambda item: item[1], reverse=True)
    if at_target[0][1] - at_target[1][1] < 6.0:
        winner = at_target[0][0]
        series_data[winner][target_idx] = round(at_target[1][1] + 7.5, 1)

    # Recompute winner cleanly
    gt_name = max(series_names, key=lambda n: series_data[n][target_idx])

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    for idx, name in enumerate(series_names):
        ax.plot(
            x,
            series_data[name],
            label=name,
            color=_COLORBLIND_SAFE[idx],
            marker=markers[idx],
            linestyle=linestyles[idx],
            linewidth=2.0,
        )
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels)
    ax.set_ylabel("Return Index" if domain == "financial" else "Biomarker Score")
    ax.set_title("Multi-Series Trajectory Comparison")
    ax.legend(loc="best", frameon=True)
    knobs = _apply_style(ax, difficulty, rotate_x=False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=knobs["dpi"], bbox_inches="tight")
    plt.close(fig)

    question = (
        f"At time point '{target_x}', which series ({', '.join(series_names)}) has the HIGHEST value? "
        f"Reply with the exact series name only."
    )
    return TaskSpec(
        task_id=out_path.stem,
        seed=seed,
        family=ChartFamily.MULTI_SERIES_CROSSING,
        difficulty=difficulty,
        domain=domain,  # type: ignore[arg-type]
        image_path=str(out_path),
        question=question,
        answer_type=AnswerType.CATEGORY,
        ground_truth=gt_name,
        underlying_data={
            "x_labels": x_labels,
            "series": series_data,
            "target_x": target_x,
        },
        visual_knobs=knobs,
    )


_GENERATORS = {
    ChartFamily.UNLABELED_BAR_COMPARE: _gen_unlabeled_bar_compare,
    ChartFamily.DUAL_AXIS_CROSSOVER: _gen_dual_axis_crossover,
    ChartFamily.STACKED_BAR_COMPOSITION: _gen_stacked_bar_composition,
    ChartFamily.TRUNCATED_AXIS_TRAP: _gen_truncated_axis_trap,
    ChartFamily.LOG_SCALE_TREND: _gen_log_scale_trend,
    ChartFamily.MULTI_SERIES_CROSSING: _gen_multi_series_crossing,
}


def generate_task(
    family: ChartFamily,
    difficulty: Difficulty,
    domain: str,
    out_dir: Path,
    seed: int,
) -> TaskSpec:
    """Generate a single synthetic chart image and its verifiable TaskSpec."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    out_path = out_dir / f"{family.value}_{difficulty.value}_{domain}_{seed}.png"
    gen_fn = _GENERATORS[family]
    return gen_fn(rng=rng, difficulty=difficulty, domain=domain, out_path=out_path, seed=seed)


def generate_suite(
    out_dir: Path,
    seeds_per_combo: int = 1,
    base_seed: int = 1000,
) -> list[TaskSpec]:
    """Generate a balanced suite across all 5 families, 3 difficulties, and 2 domains."""
    tasks: list[TaskSpec] = []
    domains = ["financial", "clinical"]
    seed_counter = base_seed
    for family in ChartFamily:
        for difficulty in Difficulty:
            for i in range(seeds_per_combo):
                domain = domains[(seed_counter + i) % 2]
                tasks.append(
                    generate_task(
                        family=family,
                        difficulty=difficulty,
                        domain=domain,
                        out_dir=out_dir / "images",
                        seed=seed_counter,
                    )
                )
                seed_counter += 1
    return tasks
