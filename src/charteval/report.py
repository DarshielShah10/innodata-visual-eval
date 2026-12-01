"""Reporting, accuracy visualization, and interactive HTML dashboard generator."""

from __future__ import annotations

import html
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .schemas import Difficulty, EvalResult, TaskSpec


def build_report(
    tasks: list[TaskSpec],
    results: list[EvalResult],
    out_dir: Path,
) -> Path:
    """Write JSON, Markdown, accuracy plot, and HTML dashboard to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    task_map = {t.task_id: t for t in tasks}

    total = len(results)
    correct = sum(1 for r in results if r.is_correct)
    overall_acc = round((correct / total) * 100.0, 2) if total else 0.0

    by_family: dict[str, list[bool]] = defaultdict(list)
    by_diff: dict[str, list[bool]] = defaultdict(list)
    for r in results:
        by_family[r.family.value].append(r.is_correct)
        by_diff[r.difficulty.value].append(r.is_correct)

    family_acc = {
        k: round((sum(v) / len(v)) * 100.0, 2) for k, v in sorted(by_family.items())
    }
    diff_acc = {
        d.value: round((sum(by_diff[d.value]) / len(by_diff[d.value])) * 100.0, 2)
        if by_diff[d.value]
        else 0.0
        for d in Difficulty
    }

    summary = {
        "total_evaluated": total,
        "total_correct": correct,
        "overall_accuracy_pct": overall_acc,
        "accuracy_by_family_pct": family_acc,
        "accuracy_by_difficulty_pct": diff_acc,
        "results": [r.model_dump() for r in results],
    }
    (out_dir / "report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Summary chart
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    ax1.bar(list(family_acc.keys()), list(family_acc.values()), color="#1f77b4")
    ax1.set_ylim(0, 105)
    ax1.set_ylabel("Accuracy (%)")
    ax1.set_title("Accuracy by Chart Family")
    ax1.tick_params(axis="x", rotation=25)
    ax1.grid(True, axis="y", linestyle="--", alpha=0.4)

    ax2.bar(list(diff_acc.keys()), list(diff_acc.values()), color=["#2ca02c", "#ff7f0e", "#d62728"])
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Accuracy (%)")
    ax2.set_title("Accuracy by Difficulty Tier")
    ax2.grid(True, axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    fig.savefig(out_dir / "summary_accuracy.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    # Markdown report
    failures = [r for r in results if not r.is_correct]
    md_lines = [
        "# ChartEval-Synth Evaluation Report",
        "",
        f"- **Total Tasks Evaluated:** {total}",
        f"- **Overall Accuracy:** {overall_acc}% ({correct}/{total})",
        "",
        "## Accuracy by Chart Family",
        "| Family | Accuracy (%) |",
        "|---|---|",
    ]
    for fam, acc in family_acc.items():
        md_lines.append(f"| `{fam}` | {acc}% |")

    md_lines.extend([
        "",
        "## Accuracy by Difficulty",
        "| Difficulty | Accuracy (%) |",
        "|---|---|",
    ])
    for diff, acc in diff_acc.items():
        md_lines.append(f"| `{diff}` | {acc}% |")

    md_lines.extend(["", f"## Failure Cases ({len(failures)})", ""])
    for r in failures[:15]:
        t = task_map.get(r.task_id)
        q = t.question if t else ""
        md_lines.append(
            f"- **{r.task_id}** (`{r.model_name}`): {r.error_reason} | Q: *{q}* | Raw: `{r.raw_response}`"
        )
    (out_dir / "report.md").write_text("\n".join(md_lines), encoding="utf-8")

    # Lightweight HTML dashboard
    cards = []
    for r in results:
        t = task_map.get(r.task_id)
        img_rel = Path(t.image_path).name if t else ""
        # Use relative path from out_dir to images/
        img_src = f"images/{img_rel}"
        badge = "<span class='pass'>PASS</span>" if r.is_correct else "<span class='fail'>FAIL</span>"
        q_html = html.escape(t.question if t else "")
        cards.append(
            f"<div class='card'>"
            f"<div class='hdr'><b>{html.escape(r.task_id)}</b> {badge}</div>"
            f"<img src='{html.escape(img_src)}' alt='chart'/>"
            f"<p><b>Q:</b> {q_html}</p>"
            f"<p><b>Ground Truth:</b> <code>{html.escape(str(r.ground_truth))}</code> | "
            f"<b>Model:</b> <code>{html.escape(str(r.parsed_answer))}</code></p>"
            f"<p class='meta'>{html.escape(r.model_name)} | {r.latency_ms} ms | {html.escape(r.error_reason or 'OK')}</p>"
            f"</div>"
        )

    dashboard = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>ChartEval-Synth Dashboard</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 24px; background: #f6f8fa; color: #1f2328; }}
  .stats {{ display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }}
  .stat {{ background: #fff; padding: 14px 18px; border-radius: 8px; border: 1px solid #d0d7de; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 16px; }}
  .card {{ background: #fff; padding: 14px; border-radius: 8px; border: 1px solid #d0d7de; }}
  .card img {{ width: 100%; border-radius: 4px; border: 1px solid #eee; margin: 8px 0; }}
  .hdr {{ display: flex; justify-content: space-between; align-items: center; }}
  .pass {{ background: #dafbe1; color: #1a7f37; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600; }}
  .fail {{ background: #ffebe9; color: #cf222e; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600; }}
  .meta {{ color: #656d76; font-size: 12px; }}
</style>
</head>
<body>
  <h1>ChartEval-Synth Inspection Dashboard</h1>
  <div class="stats">
    <div class="stat"><b>Total Tasks:</b> {total}</div>
    <div class="stat"><b>Correct:</b> {correct}</div>
    <div class="stat"><b>Overall Accuracy:</b> {overall_acc}%</div>
  </div>
  <p><img src="summary_accuracy.png" style="max-width:820px;width:100%;border-radius:8px;border:1px solid #d0d7de;" alt="Summary"/></p>
  <div class="grid">{''.join(cards)}</div>
</body>
</html>"""
    (out_dir / "dashboard.html").write_text(dashboard, encoding="utf-8")
    return out_dir / "report.md"


def build_comparison_report(
    tasks: list[TaskSpec],
    results_by_model: dict[str, list[EvalResult]],
    out_dir: Path,
) -> Path:
    """Build a unified side-by-side comparison chart, Markdown report, JSON, and HTML dashboard."""
    out_dir.mkdir(parents=True, exist_ok=True)
    models = list(results_by_model.keys())
    families = sorted({t.family.value for t in tasks})
    diffs = [d.value for d in Difficulty]

    # Compute accuracy tables
    overall: dict[str, float] = {}
    fam_table: dict[str, dict[str, float]] = {m: {} for m in models}
    diff_table: dict[str, dict[str, float]] = {m: {} for m in models}

    for m, res_list in results_by_model.items():
        overall[m] = round(100.0 * sum(r.is_correct for r in res_list) / len(res_list), 2) if res_list else 0.0
        for fam in families:
            sub = [r for r in res_list if r.family.value == fam]
            fam_table[m][fam] = round(100.0 * sum(r.is_correct for r in sub) / len(sub), 2) if sub else 0.0
        for d in diffs:
            sub = [r for r in res_list if r.difficulty.value == d]
            diff_table[m][d] = round(100.0 * sum(r.is_correct for r in sub) / len(sub), 2) if sub else 0.0

    # Grouped bar chart
    import numpy as np

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.8))
    x1 = np.arange(len(families))
    w = 0.8 / max(len(models), 1)
    for idx, m in enumerate(models):
        vals = [fam_table[m][f] for f in families]
        ax1.bar(x1 + idx * w - (len(models) - 1) * w / 2, vals, width=w, label=m)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(families, rotation=25, ha="right")
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Accuracy (%)")
    ax1.set_title("Model Accuracy by Chart Family")
    ax1.grid(True, axis="y", linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8)

    x2 = np.arange(len(diffs))
    for idx, m in enumerate(models):
        vals = [diff_table[m][d] for d in diffs]
        ax2.bar(x2 + idx * w - (len(models) - 1) * w / 2, vals, width=w, label=m)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(diffs)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Accuracy (%)")
    ax2.set_title("Model Accuracy by Difficulty Tier")
    ax2.grid(True, axis="y", linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(out_dir / "model_comparison.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    payload = {
        "total_tasks": len(tasks),
        "overall_accuracy_pct": overall,
        "by_family_pct": fam_table,
        "by_difficulty_pct": diff_table,
        "results_by_model": {m: [r.model_dump() for r in rs] for m, rs in results_by_model.items()},
    }
    (out_dir / "comparison_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # Markdown summary
    md = ["# ChartEval-Synth Multi-Model Comparison", "", f"**Tasks Evaluated per Model:** {len(tasks)}", ""]
    md.append("## Overall Accuracy")
    md.append("| Model | Accuracy (%) |")
    md.append("|---|---|")
    for m in models:
        md.append(f"| `{m}` | **{overall[m]}%** |")

    md.append("")
    md.append("## Accuracy by Chart Family")
    md.append("| Family | " + " | ".join(f"`{m}`" for m in models) + " |")
    md.append("|---|" + "|".join("---" for _ in models) + "|")
    for fam in families:
        row = " | ".join(f"{fam_table[m][fam]}%" for m in models)
        md.append(f"| `{fam}` | {row} |")

    (out_dir / "comparison_report.md").write_text("\n".join(md), encoding="utf-8")

    # Unified HTML Dashboard
    lookup: dict[str, dict[str, EvalResult]] = {t.task_id: {} for t in tasks}
    for m, rs in results_by_model.items():
        for r in rs:
            lookup[r.task_id][m] = r

    stat_boxes = "".join(
        f"<div class='stat'><b>{html.escape(m)}</b><br/>{overall[m]}%</div>" for m in models
    )
    cards = []
    for t in tasks:
        img_src = f"images/{Path(t.image_path).name}"
        rows = []
        for m in models:
            r = lookup[t.task_id].get(m)
            if not r:
                continue
            badge = "<span class='pass'>PASS</span>" if r.is_correct else "<span class='fail'>FAIL</span>"
            rows.append(
                f"<tr><td><code>{html.escape(m)}</code></td>"
                f"<td><code>{html.escape(str(r.parsed_answer))}</code></td>"
                f"<td>{badge}</td></tr>"
            )
        cards.append(
            f"<div class='card'>"
            f"<div class='hdr'><b>{html.escape(t.task_id)}</b><span class='tag'>{t.difficulty.value}</span></div>"
            f"<img src='{html.escape(img_src)}' alt='chart'/>"
            f"<p><b>Q:</b> {html.escape(t.question)}</p>"
            f"<p><b>Ground Truth:</b> <code>{html.escape(str(t.ground_truth))}</code></p>"
            f"<table><tr><th>Model</th><th>Answer</th><th>Result</th></tr>{''.join(rows)}</table>"
            f"</div>"
        )

    comp_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>ChartEval-Synth Multi-Model Comparison</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 24px; background: #f6f8fa; color: #1f2328; }}
  .stats {{ display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }}
  .stat {{ background: #fff; padding: 14px 18px; border-radius: 8px; border: 1px solid #d0d7de; min-width: 180px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }}
  .card {{ background: #fff; padding: 14px; border-radius: 8px; border: 1px solid #d0d7de; }}
  .card img {{ width: 100%; border-radius: 4px; border: 1px solid #eee; margin: 8px 0; }}
  .hdr {{ display: flex; justify-content: space-between; align-items: center; }}
  .tag {{ background: #ddf4ff; color: #0969da; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; }}
  .pass {{ background: #dafbe1; color: #1a7f37; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; }}
  .fail {{ background: #ffebe9; color: #cf222e; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 13px; }}
  th, td {{ text-align: left; padding: 4px 6px; border-bottom: 1px solid #eee; }}
</style>
</head>
<body>
  <h1>ChartEval-Synth — Multi-Model Comparison</h1>
  <div class="stats">{stat_boxes}</div>
  <p><img src="model_comparison.png" style="max-width:1050px;width:100%;border-radius:8px;border:1px solid #d0d7de;" alt="Comparison"/></p>
  <div class="grid">{''.join(cards)}</div>
</body>
</html>"""
    (out_dir / "comparison_dashboard.html").write_text(comp_html, encoding="utf-8")
    return out_dir / "comparison_report.md"
