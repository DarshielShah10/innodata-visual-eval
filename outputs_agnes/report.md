# ChartEval-Synth Evaluation Report

- **Total Tasks Evaluated:** 15
- **Overall Accuracy:** 86.67% (13/15)

## Accuracy by Chart Family
| Family | Accuracy (%) |
|---|---|
| `dual_axis_crossover` | 100.0% |
| `log_scale_trend` | 100.0% |
| `stacked_bar_composition` | 100.0% |
| `truncated_axis_trap` | 100.0% |
| `unlabeled_bar_compare` | 33.33% |

## Accuracy by Difficulty
| Difficulty | Accuracy (%) |
|---|---|
| `easy` | 100.0% |
| `medium` | 80.0% |
| `hard` | 80.0% |

## Failure Cases (2)

- **unlabeled_bar_compare_medium_clinical_1001** (`agnes-3.0-flash`): expected 5.0 (±7.00), got 15.0 | Q: *Looking at the bar chart, what is the absolute difference between 'Day 2' and 'ER-Fast'? Reply with a single number only.* | Raw: `15`
- **unlabeled_bar_compare_hard_financial_1002** (`agnes-3.0-flash`): expected 36.0 (±7.00), got 45.0 | Q: *Looking at the bar chart, what is the absolute difference between 'Q4-24' and 'Q2-25'? Reply with a single number only.* | Raw: `45`