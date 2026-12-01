# Technical Explanation — ChartEval-Synth

## 1. Problem Statement & Practical Impact
Real-world financial and clinical decisions depend heavily on reading quantitative charts (revenue margins, churn rates, patient SpO2, lactate levels, viral load trajectories). Standard visual QA benchmarks often print numeric data labels directly on bars or points, allowing multimodal models to rely on OCR shortcuts rather than genuine visual perception.

**ChartEval-Synth** is an automated synthetic benchmark pipeline that generates **unlabeled, visually challenging financial and clinical charts**, pairs them with unambiguous visual reasoning questions and **programmatically verified ground-truth answers**, and evaluates frontier multimodal models across controlled difficulty tiers.

## 2. Independent Reference Answer Validation
Every task's `ground_truth` is computed **solely from the generator's underlying numeric arrays** (`underlying_data`)—never by querying an LLM:
- Minimum separation margins are enforced during generation (e.g., at least 5–7.5 units between compared values) so visual evidence is unambiguous.
- `validator.py` independently verifies:
  1. Image file existence and minimum size.
  2. Image readability, minimum resolution (`>= 400x250`), and non-blank pixel variance (`std > 5.0`).
  3. Exact consistency between `ground_truth` and a fresh recomputation from `underlying_data`.
- Mutation tests in `tests/test_pipeline.py` prove that deliberately corrupting `ground_truth` or flipping model answers is immediately caught.

## 3. Task Variation Strategy
Rather than rewording prompts, the pipeline varies **visual perception rules** across 6 distinct chart families and 3 difficulty tiers (`easy`, `medium`, `hard`):
1. `unlabeled_bar_compare`: Subtracting two unlabeled bar heights using gridlines.
2. `dual_axis_crossover`: Tracking the right-hand y-axis without confusing it with the left-hand y-axis.
3. `stacked_bar_composition`: Measuring only the middle segment (`top - bottom`) rather than the cumulative top edge.
4. `truncated_axis_trap`: Resisting visual height-ratio illusions when the y-axis starts above zero.
5. `log_scale_trend`: Interpolating values on a base-10 logarithmic y-axis.
6. `multi_series_crossing`: Tracking overlapping colored/dashed trajectories at a target time point.

Difficulty knobs control gridline opacity (`0.45` → `0.22`), x-axis label rotation (`0°` → `55°`), series/category density, and numeric tolerance.

## 4. Model Evaluation Findings
Evaluated on the same 15-task benchmark (`seed=1000`):
- **`google/gemini-2.5-flash`:** **100.0% (15/15)** across all 5 evaluated families and all difficulty tiers.
- **`agnes-3.0-flash`:** **86.67% (13/15)** — scored 100% on dual-axis, log-scale, stacked-bar, and truncated-axis tasks, and dropped to 80% on `medium`/`hard` due to gridline-reading errors on `unlabeled_bar_compare` (`33.33%`).
- **`openai/gpt-4o-mini`:** **26.67% (4/15)**, exposing concrete visual weaknesses:
  - **Stacked Bar Composition (0%):** Consistently read near the cumulative top edge (`60`/`50`) instead of subtracting `top - bottom`.
  - **Logarithmic Scales (0%):** Defaulted to `1000` on all 3 log-scale tasks regardless of actual position (`39.2`, `153.5`, `1811.8`).
  - **Dual-Axis Confusion (33.3%):** Mixed up left and right y-axis curves on medium/hard tasks.
  - **Truncated-Axis Trap (66.7%):** Fell for the visual height illusion on `truncated_axis_trap_easy_clinical_1009`.

## 5. Declared Tools, Libraries & Models Used
- **Language & Libraries:** Python 3.15, `matplotlib`, `numpy`, `pillow`, `pydantic`, `httpx`, `python-dotenv`, `pytest`.
- **Evaluated Multimodal Models:** `google/gemini-2.5-flash` (OpenRouter), `openai/gpt-4o-mini` (OpenRouter), `agnes-3.0-flash` (Agnes AI API).
- **Development Assistance:** Built with Antigravity AI coding assistant.
