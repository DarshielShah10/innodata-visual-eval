# Validation Evidence & Test Logs

## 1. Automated Unit, Validation & Mutation Tests
Command:
```powershell
$env:PYTHONPATH="src"
.\.venv\Scripts\pytest.exe -v
```
Result: **5/5 passed**
- `test_generate_and_validate_all_families`: Verified all 6 chart families × 3 difficulties generate valid, non-blank PNGs with consistent ground truths.
- `test_mutation_catches_corrupted_ground_truth`: Proved that adding `+50.0` to `ground_truth` causes `validate_task` to fail `ground_truth_consistent`.
- `test_mutation_catches_wrong_model_answer`: Proved that inverting a boolean answer causes `score_answer` to reject it.
- `test_answer_parser_handles_formats`: Verified numeric, comma-separated, boolean, and category extraction.
- `test_mock_end_to_end_evaluation`: Verified full offline pipeline execution.

## 2. Live Model Evaluation Metrics (`seed=1000`, 15 Tasks)
| Metric | `google/gemini-2.5-flash` | `agnes-3.0-flash` | `openai/gpt-4o-mini` |
|---|---|---|---|
| Overall Accuracy | **100.0% (15/15)** | **86.67% (13/15)** | **26.67% (4/15)** |
| `unlabeled_bar_compare` | 100.0% | 33.33% | 33.33% |
| `dual_axis_crossover` | 100.0% | 100.0% | 33.33% |
| `stacked_bar_composition` | 100.0% | 100.0% | 0.0% |
| `truncated_axis_trap` | 100.0% | 100.0% | 66.67% |
| `log_scale_trend` | 100.0% | 100.0% | 0.0% |

## 3. Documented Failure Cases & Engineering Fixes
- **Transient API 503 Handling:** During initial OpenRouter evaluation, a `503 Service Unavailable` occurred. Added a 4-attempt exponential backoff retry loop in `src/charteval/evaluator.py` for HTTP `429/502/503/504`.
- **Credit Exhaustion Handling:** Added `compare-saved` CLI command so previously evaluated `report.json` outputs can be merged into `comparison_dashboard.html` without re-running paid API calls.
- **Sample Model Failure Logs:** See `outputs_gpt4o_mini/report.md` and `outputs_compare/comparison_dashboard.html`.
