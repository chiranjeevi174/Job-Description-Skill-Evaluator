# Evaluation Results: Job Description Skill Evaluator

> **Metric Evaluation Report**  
> Computed from all 50 validated ground-truth job descriptions (`JD001`–`JD050`) following `reports/evaluation_methodology.md`.

---

## 1. Dataset & Ground-Truth Overview

| Metric | Count | Details |
| :--- | :---: | :--- |
| **Evaluated Job Descriptions** | 50 | `JD001`–`JD050` (merged from Batches 1–5) |
| **Total Predicted Tags (Original)** | 200 | Raw predictions in `original_model_tags` |
| **Total Predicted Tags (Normalized)** | 200 | Set-based count after controlled synonym normalization |
| **Total Ground-Truth Skills** | 227 | 177 required + 50 optional approved skills |

---

## 2. Strict vs. Normalized Evaluation Results

### Aggregate Counts (Micro Pools)

| Evaluation Mode | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) |
| :--- | :---: | :---: | :---: |
| **Strict (Exact Match)** | 154 | 46 | 73 |
| **Normalized (Synonym-Aware)** | 172 | 28 | 55 |
| **Change from Normalization** | +18 | -18 | -18 |

### Precision, Recall, and F1-Score

> **Zero-Division Convention**: `zero_division = 0` is applied when a denominator (`TP + FP`, `TP + FN`, or `Precision + Recall`) is zero.

| Evaluation Mode | Averaging | Precision | Recall | F1-Score | Underlying Ratio (Micro) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Strict (Exact Match)** | **Micro** | 0.7700 (77.00%) | 0.6784 (67.84%) | 0.7213 (72.13%) | `P=154/200`, `R=154/227` |
| **Strict (Exact Match)** | **Macro** | 0.7831 (78.31%) | 0.6723 (67.23%) | 0.7082 (70.82%) | Mean across 50 JDs |
| **Normalized (Synonym-Aware)** | **Micro** | 0.8600 (86.00%) | 0.7577 (75.77%) | 0.8056 (80.56%) | `P=172/200`, `R=172/227` |
| **Normalized (Synonym-Aware)** | **Macro** | 0.8765 (87.65%) | 0.7493 (74.93%) | 0.7907 (79.07%) | Mean across 50 JDs |

---

## 3. Required vs. Optional Skill Recall (Normalized)

| Skill Priority | Correctly Predicted | Total Ground Truth | Recall | Missing Count (`FN`) |
| :--- | :---: | :---: | :---: | :---: |
| **Required Skills** | 152 | 177 | 0.8588 (85.88%) | 25 |
| **Optional Skills** | 20 | 50 | 0.4000 (40.00%) | 30 |
| **Combined Ground Truth** | 172 | 227 | 0.7577 (75.77%) | 55 |

---

## 4. Key Analytical Observations

### Impact of Controlled Synonym Normalization
- Normalizing controlled variants (`Excel` → `Microsoft Excel`, `JS` → `JavaScript`, `ML` → `Machine Learning`, `Financial Modeling` → `Financial Modelling`, `Node` → `Node.js`, `Postgres` → `PostgreSQL`, `API` → `REST APIs`, `Social Media` → `Social Media Marketing`) recovered **18 predictions** that strict matching penalized as both a False Positive and a False Negative.
- Micro Precision rose from **77.00%** (154/200) to **86.00%** (172/200).
- Micro Recall rose from **67.84%** (154/227) to **75.77%** (172/227).
- Micro F1 improved by **8.43 percentage points** (from **72.13%** to **80.56%**).

### Micro vs. Macro Metrics
- Under normalized evaluation, Micro F1 (**80.56%**) and Macro F1 (**79.07%**) track closely together, indicating balanced performance across job descriptions regardless of how many skills each posting requests.

### Required vs. Optional Recall
- The model achieves substantially higher recall on **required skills** (**85.88%**, 152/177) than on **optional skills** (**40.00%**, 20/50).
- Over half of all missed skills (30 out of 55 total FNs) come from optional cues (*Nice to have*, *Bonus if*, *is a plus, not a must*), whereas 25 FNs are omitted required skills.

### Remaining Errors
- Even after synonym normalization, **28 False Positives** remain (driven by non-taxonomy soft skills and unsupported domain/company hallucinations), alongside **55 False Negatives**.
