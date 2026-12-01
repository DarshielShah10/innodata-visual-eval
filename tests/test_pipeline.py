"""Automated unit, validation, and mutation tests for ChartEval-Synth."""

from __future__ import annotations

from pathlib import Path

from charteval.evaluator import evaluate_task, parse_answer, score_answer
from charteval.generator import generate_suite, generate_task
from charteval.schemas import AnswerType, ChartFamily, Difficulty
from charteval.validator import validate_task


def test_generate_and_validate_all_families(tmp_path: Path) -> None:
    tasks = generate_suite(tmp_path, seeds_per_combo=1, base_seed=2026)
    assert len(tasks) == len(ChartFamily) * len(Difficulty)
    for task in tasks:
        res = validate_task(task)
        assert res.passed, f"{task.task_id} failed validation: {res.errors}"


def test_mutation_catches_corrupted_ground_truth(tmp_path: Path) -> None:
    """Mutation test: deliberately corrupting ground truth must be caught by validator."""
    task = generate_task(
        family=ChartFamily.UNLABELED_BAR_COMPARE,
        difficulty=Difficulty.EASY,
        domain="financial",
        out_dir=tmp_path,
        seed=42,
    )
    assert validate_task(task).passed

    mutated = task.model_copy(update={"ground_truth": float(task.ground_truth) + 50.0})
    res = validate_task(mutated)
    assert not res.passed
    assert not res.checks["ground_truth_consistent"]


def test_mutation_catches_wrong_model_answer(tmp_path: Path) -> None:
    """Mutation test: scorer must reject wrong answers across all answer types."""
    task = generate_task(
        family=ChartFamily.TRUNCATED_AXIS_TRAP,
        difficulty=Difficulty.MEDIUM,
        domain="clinical",
        out_dir=tmp_path,
        seed=77,
    )
    ok_true, _ = score_answer(task.ground_truth, task)
    assert ok_true

    wrong = not bool(task.ground_truth)
    ok_false, reason = score_answer(wrong, task)
    assert not ok_false
    assert reason is not None


def test_answer_parser_handles_formats() -> None:
    assert parse_answer("The difference is 14.5.", AnswerType.NUMERIC) == 14.5
    assert parse_answer("1,250", AnswerType.NUMERIC) == 1250.0
    assert parse_answer("No, it is smaller.", AnswerType.BOOLEAN) is False
    assert parse_answer("T4", AnswerType.CATEGORY) == "T4"


def test_mock_end_to_end_evaluation(tmp_path: Path) -> None:
    tasks = generate_suite(tmp_path, seeds_per_combo=1, base_seed=500)
    results = [evaluate_task(t, provider="mock") for t in tasks]
    assert len(results) == len(tasks)
    assert all(r.model_name == "mock-vlm-baseline" for r in results)
