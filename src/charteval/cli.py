"""Command-line interface for ChartEval-Synth pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from .evaluator import evaluate_task
from .generator import generate_suite
from .report import build_comparison_report, build_report
from .schemas import EvalResult, TaskSpec
from .validator import validate_task


def _save_tasks(tasks: list[TaskSpec], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "tasks.json"
    path.write_text(json.dumps([t.model_dump() for t in tasks], indent=2), encoding="utf-8")
    return path


def _load_tasks(path: Path) -> list[TaskSpec]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [TaskSpec.model_validate(item) for item in raw]


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="ChartEval-Synth: Synthetic Visual Benchmark Pipeline")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("generate", help="Generate synthetic chart tasks")
    p_gen.add_argument("--out", type=Path, default=Path("outputs"))
    p_gen.add_argument("--per-combo", type=int, default=1)
    p_gen.add_argument("--seed", type=int, default=1000)

    p_val = sub.add_parser("validate", help="Validate generated tasks")
    p_val.add_argument("--tasks", type=Path, default=Path("outputs/tasks.json"))

    p_eval = sub.add_parser("evaluate", help="Evaluate a multimodal model on generated tasks")
    p_eval.add_argument("--tasks", type=Path, default=Path("outputs/tasks.json"))
    p_eval.add_argument("--out", type=Path, default=Path("outputs"))
    p_eval.add_argument("--provider", choices=["mock", "gemini", "openai", "openrouter", "agnes", "anthropic"], default="mock")
    p_eval.add_argument("--model", type=str, default=None)

    p_all = sub.add_parser("run-all", help="Generate, validate, evaluate, and build report end-to-end")
    p_all.add_argument("--out", type=Path, default=Path("outputs"))
    p_all.add_argument("--per-combo", type=int, default=1)
    p_all.add_argument("--seed", type=int, default=1000)
    p_all.add_argument("--provider", choices=["mock", "gemini", "openai", "openrouter", "agnes", "anthropic"], default="mock")
    p_all.add_argument("--model", type=str, default=None)

    p_cmp = sub.add_parser("compare", help="Generate tasks once, validate, and compare multiple models side-by-side")
    p_cmp.add_argument("--out", type=Path, default=Path("outputs_compare"))
    p_cmp.add_argument("--per-combo", type=int, default=2)
    p_cmp.add_argument("--seed", type=int, default=1000)
    p_cmp.add_argument(
        "--targets",
        type=str,
        default="openrouter:google/gemini-2.5-flash,openrouter:openai/gpt-4o-mini",
        help="Comma-separated provider:model pairs",
    )

    p_merge = sub.add_parser("compare-saved", help="Build unified comparison report from saved report.json files")
    p_merge.add_argument("--tasks", type=Path, required=True)
    p_merge.add_argument("--reports", nargs="+", type=Path, required=True)
    p_merge.add_argument("--out", type=Path, default=Path("outputs_compare_saved"))

    args = parser.parse_args()

    if args.cmd == "generate":
        tasks = generate_suite(args.out, seeds_per_combo=args.per_combo, base_seed=args.seed)
        path = _save_tasks(tasks, args.out)
        print(f"Generated {len(tasks)} tasks -> {path}")

    elif args.cmd == "validate":
        tasks = _load_tasks(args.tasks)
        results = [validate_task(t) for t in tasks]
        passed = sum(1 for r in results if r.passed)
        print(f"Validated {passed}/{len(results)} tasks passed.")
        for r in results:
            if not r.passed:
                print(f"  FAIL {r.task_id}: {r.errors}")
        if passed != len(results):
            raise SystemExit(1)

    elif args.cmd == "evaluate":
        tasks = _load_tasks(args.tasks)
        eval_results: list[EvalResult] = [
            evaluate_task(t, provider=args.provider, model=args.model) for t in tasks
        ]
        report_path = build_report(tasks, eval_results, args.out)
        print(f"Evaluated {len(eval_results)} tasks -> {report_path}")

    elif args.cmd == "run-all":
        tasks = generate_suite(args.out, seeds_per_combo=args.per_combo, base_seed=args.seed)
        _save_tasks(tasks, args.out)
        val_results = [validate_task(t) for t in tasks]
        val_passed = sum(1 for v in val_results if v.passed)
        print(f"Generated {len(tasks)} tasks | Validated {val_passed}/{len(tasks)}")
        if val_passed != len(tasks):
            raise SystemExit(1)
        eval_results = [
            evaluate_task(t, provider=args.provider, model=args.model) for t in tasks
        ]
        report_path = build_report(tasks, eval_results, args.out)
        print(f"Report & dashboard ready -> {report_path}")

    elif args.cmd == "compare":
        tasks = generate_suite(args.out, seeds_per_combo=args.per_combo, base_seed=args.seed)
        _save_tasks(tasks, args.out)
        val_results = [validate_task(t) for t in tasks]
        val_passed = sum(1 for v in val_results if v.passed)
        (args.out / "validation_report.json").write_text(
            json.dumps([v.model_dump() for v in val_results], indent=2),
            encoding="utf-8",
        )
        print(f"Generated {len(tasks)} tasks | Validated {val_passed}/{len(tasks)}")
        if val_passed != len(tasks):
            raise SystemExit(1)

        results_by_model: dict[str, list[EvalResult]] = {}
        for spec in [s.strip() for s in args.targets.split(",") if s.strip()]:
            prov, model_name = spec.split(":", 1) if ":" in spec else (spec, None)
            label = model_name or prov
            print(f"Evaluating {label}...")
            results_by_model[label] = [
                evaluate_task(t, provider=prov, model=model_name) for t in tasks
            ]
        cmp_path = build_comparison_report(tasks, results_by_model, args.out)
        print(f"Comparison report & dashboard ready -> {cmp_path}")

    elif args.cmd == "compare-saved":
        import shutil

        tasks = _load_tasks(args.tasks)
        args.out.mkdir(parents=True, exist_ok=True)
        img_out = args.out / "images"
        img_out.mkdir(parents=True, exist_ok=True)
        for t in tasks:
            src_img = Path(t.image_path)
            if src_img.is_file():
                shutil.copy2(src_img, img_out / src_img.name)

        results_by_model = {}
        for rpath in args.reports:
            data = json.loads(rpath.read_text(encoding="utf-8"))
            parsed = [EvalResult.model_validate(item) for item in data["results"]]
            if parsed:
                results_by_model[parsed[0].model_name] = parsed
        cmp_path = build_comparison_report(tasks, results_by_model, args.out)
        print(f"Saved comparison ready -> {cmp_path}")


if __name__ == "__main__":
    main()
