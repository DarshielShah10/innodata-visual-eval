# ChartEval-Synth — No-Shortcut Visual Chart Benchmark

**Innodata AI Hackathon (Track 2: Visual Problem & Model Evaluation)**

An automated synthetic benchmark pipeline that generates **financial and clinical charts without printed data labels**, pairs them with unambiguous visual reasoning questions and **programmatically verified ground-truth answers**, and evaluates frontier multimodal LLMs across controlled difficulty tiers.

---

## Why This Matters
Real-world financial and clinical dashboards rely on visual chart reading—dual y-axes, stacked segments, log scales, and truncated axes. Standard OCR benchmarks are already solved by frontier models, whereas **unlabeled visual chart reasoning** exposes genuine perception failures (reading bar heights against gridlines, confusing left/right axes, or falling for truncated-axis illusions).

## 5 Chart Families & 3 Difficulty Tiers
1. `unlabeled_bar_compare` — Reading and subtracting unlabeled bar heights against gridlines.
2. `dual_axis_crossover` — Tracking the right-hand y-axis without confusing it with the left-hand axis.
3. `stacked_bar_composition` — Extracting the middle segment height (`top - bottom`) rather than the cumulative top edge.
4. `truncated_axis_trap` — Avoiding visual height-ratio illusions when the y-axis does not start at 0.
5. `log_scale_trend` — Reading values accurately on a base-10 logarithmic y-axis.

Each family is generated across `easy`, `medium`, and `hard` visual tiers (varying gridline opacity, label rotation, and series density).

---

## Quick Start

```powershell
cd D:\Darshiel_Shah\innodata-visual-eval
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"

# 1. Run automated unit + validation + mutation tests
pytest -v

# 2. Run the full pipeline offline (mock baseline) and inspect outputs
python -m charteval.cli run-all --out outputs --per-combo 1 --provider mock

# 3. Evaluate a real frontier multimodal model (set your API key first)
$env:GEMINI_API_KEY = "your-key-here"
python -m charteval.cli run-all --out outputs_gemini --per-combo 2 --provider gemini --model gemini-2.5-flash
```

Supported providers: `mock`, `gemini`, `openai`, `anthropic`.

## Generated Outputs
After running `run-all`, inspect the output directory:
- `tasks.json` — Full task specs, questions, visual knobs, and ground truths
- `images/` — Generated PNG charts
- `report.json` & `report.md` — Accuracy metrics and failure cases
- `summary_accuracy.png` — Accuracy breakdown by chart family and difficulty
- `dashboard.html` — Interactive browser dashboard to inspect every chart, ground truth, and model prediction
