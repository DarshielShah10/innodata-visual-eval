# Innodata AI Hackathon — Slide Deck Content (Track 2)

Copy these directly into your official 11-slide `Innodata | H2S` presentation template:

---

### Slide 1: Title
- **Team Name:** *(Your Team Name, e.g., ChartEval-Synth / Solo)*
- **Team Leader Name:** Darshiel Shah
- **Problem Statement:** Evaluating true visual chart understanding in multimodal AI models without OCR shortcuts, using automated synthetic generation and verifiable ground-truth answers.

---

### Slide 2: Brief about the Idea
Build **ChartEval-Synth**, an automated pipeline that generates unlabeled synthetic financial and clinical charts, visual reasoning questions, and mathematically verified reference answers—then evaluates frontier multimodal LLMs to expose real-world perception failures.

---

### Slide 3: Opportunity & USP
- **Why existing benchmarks fall short:** Most chart datasets print data labels on bars/points, letting AI models cheat via OCR instead of reading visual geometry.
- **USP of ChartEval-Synth:**
  1. **Zero OCR Shortcuts:** Unlabeled bars, stacked middle segments, dual y-axes, log scales, and truncated-axis optical illusions.
  2. **100% Independent Ground Truth:** Answers are derived deterministically from the generator's raw data arrays—zero LLM-as-judge or manual labeling.
  3. **Zero Data Leakage:** Infinite seed-controlled fresh charts across `easy`, `medium`, and `hard` visual tiers.

---

### Slide 4: List of Features
- **6 Chart Families & 3 Difficulty Tiers:** `unlabeled_bar_compare`, `dual_axis_crossover`, `stacked_bar_composition`, `truncated_axis_trap`, `log_scale_trend`, `multi_series_crossing`.
- **Independent Sanity & Mutation Validator:** Verifies image resolution/variance and recomputes ground truth from raw data.
- **Multi-Provider Evaluator:** Runs `gemini`, `openai`, `anthropic`, `openrouter`, and offline `mock` baselines with retry backoff.
- **Automated Reporting & Web Dashboard:** Outputs `model_comparison.png`, `comparison_report.md`, and `comparison_dashboard.html`.

---

### Slide 5: Process Flow Diagram
```mermaid
flowchart LR
    A["Seed + Domain + Difficulty"] --> B["Synthetic Chart Generator (matplotlib)"]
    B --> C["Chart PNG + Question + Raw Data"]
    C --> D["Independent Validator (Image + Math Checks)"]
    D --> E["Multimodal LLM Evaluator (OpenRouter)"]
    E --> F["Deterministic Scorer & Comparison Dashboard"]
```

---

### Slide 6: Wireframes / Interface
- **CLI Control Panel:** `python -m charteval.cli compare --out outputs_compare ...`
- **Web Inspection Dashboard:** Embed a screenshot of `outputs_compare/comparison_dashboard.html` showing charts side-by-side with Ground Truth and Model Pass/Fail badges.

---

### Slide 7: Architecture Diagram
```mermaid
flowchart TD
    CLI["cli.py (generate / validate / evaluate / compare)"] --> GEN["generator.py (6 Chart Families)"]
    CLI --> VAL["validator.py (Image & Math Verification)"]
    CLI --> EVAL["evaluator.py (Parser, Scorer, API Clients)"]
    GEN --> SCHEMA["schemas.py (TaskSpec, EvalResult)"]
    VAL --> SCHEMA
    EVAL --> SCHEMA
    EVAL --> REP["report.py (JSON, MD, PNG, HTML Dashboard)"]
```

---

### Slide 8: Technologies Used
Python 3.15, `matplotlib`, `numpy`, `pillow`, `pydantic`, `httpx`, `pytest`, OpenRouter & Agnes AI Multimodal APIs (`google/gemini-2.5-flash`, `agnes-3.0-flash`, `openai/gpt-4o-mini`).

---

### Slide 9: Estimated Implementation Cost
Low execution cost using open-source Python tooling (`matplotlib`, `pytest`) and lightweight API evaluation (~15–36 image-prompt calls per model).

---

### Slide 10: Deliverables & Key Findings
- **Deliverables:** Runnable source code, 15+ validated sample tasks, `pytest` + mutation test logs, technical documentation, and live dashboard demo.
- **Key Findings (`seed=1000`):**
  - `google/gemini-2.5-flash`: **100.0% (15/15)**
  - `agnes-3.0-flash`: **86.67% (13/15)** — strong on structural charts, missed `medium`/`hard` unlabeled bar gridline subtraction (`33.3%`).
  - `openai/gpt-4o-mini`: **26.67% (4/15)** — failed on stacked middle segments (0%), log scales (0%), dual-axis tracking (33.3%), and truncated-axis illusions.
- *(Embed `outputs_compare/model_comparison.png` on this slide!)*

---

### Slide 11: Thank You
*(Add your contact / GitHub repo link)*
