# ChartEval-Synth Multi-Model Comparison

**Tasks Evaluated per Model:** 15

## Overall Accuracy
| Model | Accuracy (%) |
|---|---|
| `google/gemini-2.5-flash` | **100.0%** |
| `openai/gpt-4o-mini` | **26.67%** |
| `agnes-3.0-flash` | **86.67%** |

## Accuracy by Chart Family
| Family | `google/gemini-2.5-flash` | `openai/gpt-4o-mini` | `agnes-3.0-flash` |
|---|---|---|---|
| `dual_axis_crossover` | 100.0% | 33.33% | 100.0% |
| `log_scale_trend` | 100.0% | 0.0% | 100.0% |
| `stacked_bar_composition` | 100.0% | 0.0% | 100.0% |
| `truncated_axis_trap` | 100.0% | 66.67% | 100.0% |
| `unlabeled_bar_compare` | 100.0% | 33.33% | 33.33% |