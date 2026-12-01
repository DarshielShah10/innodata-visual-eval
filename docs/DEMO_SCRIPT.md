# 2-Minute Walkthrough Demo Video Script

1. **0:00–0:25 (The Problem):**
   - Show an example chart from `outputs_compare/images/` and explain: *"Most AI chart tests print numbers on top of bars so models cheat with OCR. ChartEval-Synth removes all data labels and tests true visual reading."*
2. **0:25–0:55 (Automated Tests & Mutation Proof):**
   - Run in terminal:
     `.\.venv\Scripts\pytest.exe -v`
   - Point out all 5 tests passing, including the mutation test proving corrupted answers are caught.
3. **0:55–1:25 (End-to-End Pipeline Run):**
   - Run in terminal:
     `.\.venv\Scripts\python.exe -m charteval.cli run-all --out outputs_demo --per-combo 1 --provider mock`
   - Show it generating, validating 100% of tasks, evaluating, and building the report in seconds.
4. **1:25–2:00 (Real Model Findings & Dashboard):**
   - Open `outputs_compare/comparison_dashboard.html` in your browser.
   - Scroll through `model_comparison.png` and show a real failure case (e.g., GPT-4o-mini answering `60` on a stacked bar where the middle layer is `26`, or `1000` on a `39.2` log-scale chart, while Gemini 2.5 Flash got `100%`).
