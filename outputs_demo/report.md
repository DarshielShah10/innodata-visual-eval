# ChartEval-Synth Evaluation Report

- **Total Tasks Evaluated:** 18
- **Overall Accuracy:** 61.11% (11/18)

## Accuracy by Chart Family
| Family | Accuracy (%) |
|---|---|
| `dual_axis_crossover` | 33.33% |
| `log_scale_trend` | 33.33% |
| `multi_series_crossing` | 100.0% |
| `stacked_bar_composition` | 100.0% |
| `truncated_axis_trap` | 33.33% |
| `unlabeled_bar_compare` | 66.67% |

## Accuracy by Difficulty
| Difficulty | Accuracy (%) |
|---|---|
| `easy` | 100.0% |
| `medium` | 50.0% |
| `hard` | 33.33% |

## Failure Cases (7)

- **unlabeled_bar_compare_hard_financial_1002** (`mock-vlm-baseline`): expected 36.0 (±3.00), got 71.4 | Q: *Looking at the bar chart, what is the absolute difference between 'Q4-24' and 'Q2-25'? Reply with a single number only.* | Raw: `71.4`
- **dual_axis_crossover_medium_financial_1004** (`mock-vlm-baseline`): expected 'T1', got 'T2' | Q: *Using the right-hand y-axis (Churn Rate (%)), at which time point (T1..T7) does Churn Rate (%) reach its highest value? Reply with the time point label only (e.g., T3).* | Raw: `T2`
- **dual_axis_crossover_hard_clinical_1005** (`mock-vlm-baseline`): expected 'T8', got 'T1' | Q: *Using the right-hand y-axis (Lactate (mmol/L)), at which time point (T1..T9) does Lactate (mmol/L) reach its highest value? Reply with the time point label only (e.g., T3).* | Raw: `T1`
- **truncated_axis_trap_medium_financial_1010** (`mock-vlm-baseline`): expected False, got True | Q: *Based on the actual numeric values on the y-axis, is the value for 'East' more than 1.5 times the value for 'South'? Reply with 'Yes' or 'No' only.* | Raw: `Yes`
- **truncated_axis_trap_hard_clinical_1011** (`mock-vlm-baseline`): expected False, got True | Q: *Based on the actual numeric values on the y-axis, is the value for 'Cardio' more than 1.5 times the value for 'Day 4'? Reply with 'Yes' or 'No' only.* | Raw: `Yes`
- **log_scale_trend_medium_clinical_1013** (`mock-vlm-baseline`): expected 39.2 (±5.88), got 76.7 | Q: *On this logarithmic y-axis chart, approximately what is the value at 'W2'? Reply with a single number only.* | Raw: `76.7`
- **log_scale_trend_hard_financial_1014** (`mock-vlm-baseline`): expected 153.5 (±15.35), got 265.3 | Q: *On this logarithmic y-axis chart, approximately what is the value at 'W3'? Reply with a single number only.* | Raw: `265.3`