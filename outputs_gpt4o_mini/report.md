# ChartEval-Synth Evaluation Report

- **Total Tasks Evaluated:** 15
- **Overall Accuracy:** 26.67% (4/15)

## Accuracy by Chart Family
| Family | Accuracy (%) |
|---|---|
| `dual_axis_crossover` | 33.33% |
| `log_scale_trend` | 0.0% |
| `stacked_bar_composition` | 0.0% |
| `truncated_axis_trap` | 66.67% |
| `unlabeled_bar_compare` | 33.33% |

## Accuracy by Difficulty
| Difficulty | Accuracy (%) |
|---|---|
| `easy` | 20.0% |
| `medium` | 20.0% |
| `hard` | 40.0% |

## Failure Cases (11)

- **unlabeled_bar_compare_easy_financial_1000** (`openai/gpt-4o-mini`): expected 22.0 (±5.00), got 40.0 | Q: *Looking at the bar chart, what is the absolute difference between 'Q2-25' and 'Q4-24'? Reply with a single number only.* | Raw: `40`
- **unlabeled_bar_compare_medium_clinical_1001** (`openai/gpt-4o-mini`): expected 5.0 (±7.00), got 20.0 | Q: *Looking at the bar chart, what is the absolute difference between 'Day 2' and 'ER-Fast'? Reply with a single number only.* | Raw: `20`
- **dual_axis_crossover_medium_financial_1004** (`openai/gpt-4o-mini`): expected 'T1', got 'T6' | Q: *Using the right-hand y-axis (Churn Rate (%)), at which time point (T1..T7) does Churn Rate (%) reach its highest value? Reply with the time point label only (e.g., T3).* | Raw: `T6`
- **dual_axis_crossover_hard_clinical_1005** (`openai/gpt-4o-mini`): expected 'T8', got 'T6' | Q: *Using the right-hand y-axis (Lactate (mmol/L)), at which time point (T1..T9) does Lactate (mmol/L) reach its highest value? Reply with the time point label only (e.g., T3).* | Raw: `T6`
- **stacked_bar_composition_easy_financial_1006** (`openai/gpt-4o-mini`): expected 26.0 (±5.00), got 60.0 | Q: *In the stacked bar chart, what is the value of ONLY the 'Licenses' segment (middle layer) for 'Q3-25'? Reply with a single number only.* | Raw: `60`
- **stacked_bar_composition_medium_clinical_1007** (`openai/gpt-4o-mini`): expected 20.0 (±8.00), got 50.0 | Q: *In the stacked bar chart, what is the value of ONLY the 'Moderate' segment (middle layer) for 'Day 5'? Reply with a single number only.* | Raw: `50`
- **stacked_bar_composition_hard_financial_1008** (`openai/gpt-4o-mini`): expected 44.0 (±8.00), got 60.0 | Q: *In the stacked bar chart, what is the value of ONLY the 'Licenses' segment (middle layer) for 'Q2-25'? Reply with a single number only.* | Raw: `60`
- **truncated_axis_trap_easy_clinical_1009** (`openai/gpt-4o-mini`): expected False, got True | Q: *Based on the actual numeric values on the y-axis, is the value for 'Ward A' more than 1.5 times the value for 'Day 1'? Reply with 'Yes' or 'No' only.* | Raw: `Yes`
- **log_scale_trend_easy_financial_1012** (`openai/gpt-4o-mini`): expected 1811.8 (±452.95), got 1000.0 | Q: *On this logarithmic y-axis chart, approximately what is the value at 'W4'? Reply with a single number only.* | Raw: `1000`
- **log_scale_trend_medium_clinical_1013** (`openai/gpt-4o-mini`): expected 39.2 (±13.72), got 1000.0 | Q: *On this logarithmic y-axis chart, approximately what is the value at 'W2'? Reply with a single number only.* | Raw: `1000`
- **log_scale_trend_hard_financial_1014** (`openai/gpt-4o-mini`): expected 153.5 (±53.72), got 1000.0 | Q: *On this logarithmic y-axis chart, approximately what is the value at 'W3'? Reply with a single number only.* | Raw: `1000`