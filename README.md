# Job Description Skill Evaluator

> **Submission Summary:** [`reports/submission_summary.pdf`](reports/submission_summary.pdf) | **Full Technical Guide:** [`reports/complete_project_explanation.md`](reports/complete_project_explanation.md)

A Python-based evaluation system that audits and measures the accuracy of an existing automated skill-tagging model across 50 job descriptions against a predefined 54-skill taxonomy.

> **Scope Note**: This project evaluates pre-existing model predictions (`model_tags` in `data/raw/job_descriptions.csv`); it does **not** train or modify the underlying skill-extraction model.

---

## 1. Project Overview & Assignment Objective

Automated skill-tagging models extract structured labels from unstructured job postings to support search filters and candidate-job matching. When predictions omit requested skills, invent unsupported tags, or deviate from canonical taxonomy names, matching quality degrades.

The objective of this project is to:
1. Inspect and validate the 50-posting dataset and 54-skill canonical taxonomy.
2. Define a clear, reproducible evaluation methodology covering `TP`, `FP`, `FN`, controlled synonym normalization, and required vs. optional skill separation.
3. Evaluate all 50 job descriptions (`JD001`–`JD050`) with strict and normalized Precision, Recall, and F1-score.
4. Diagnose recurring failure patterns with posting-level evidence and propose a testable improvement strategy.

---

## 2. Dataset Information

- **Job Descriptions (`data/raw/job_descriptions.csv`)**: **50** postings (`JD001`–`JD050`) spanning 10 roles (5 per role) and 10 synthetic organizations, containing **200** raw model-predicted tag instances (**61** unique tag strings; 1–7 per posting, mean `4.00`).
- **Approved Skill Taxonomy (`data/raw/skill_taxonomy.csv`)**: **54** canonical technical and professional skills (`0` nulls, `0` duplicates).
- **Validated Annotations (`data/annotated/merged_annotations.csv`)**: Merged from 5 batches ([`batch_01.csv`](data/annotated/batches/batch_01.csv)–[`batch_05.csv`](data/annotated/batches/batch_05.csv)), containing **227** explicitly supported ground-truth skills (**177** required + **50** optional).

---

## 3. Evaluation Methodology Summary

- **Correct (`TP`)**: Predicted tag matches an approved taxonomy skill (after valid synonym normalization in normalized mode) and is explicitly supported by the job description text.
- **Wrong (`FP`)**: Predicted tag is absent from the approved taxonomy, unsupported by the job description text, or inferred without sufficient textual evidence.
- **Missing (`FN`)**: Approved taxonomy skill explicitly mentioned in the job description (required or optional) that is absent from predictions.
- **Controlled Synonym Normalization**: Applies 8 context-verified mappings (`Excel` → `Microsoft Excel`, `JS` → `JavaScript`, `ML` → `Machine Learning`, `Financial Modeling` → `Financial Modelling`, `Postgres` → `PostgreSQL`, `Node` → `Node.js`, `API` → `REST APIs`, `Social Media` → `Social Media Marketing`) without automated fuzzy matching, while preserving `original_model_tags`.
- **Required vs. Optional Separation**: Mandatory skills are tracked separately from preferred/nice-to-have/bonus skills. Omitted optional skills are not mislabeled as missing required skills, yet still count toward overall `FN` while Required and Optional recall are reported separately.

Full specification: [`reports/evaluation_methodology.md`](reports/evaluation_methodology.md).

---

## 4. Headline Evaluation Results

| Evaluation Mode | Averaging | `TP` | `FP` | `FN` | Precision | Recall | F1-Score |
|---|---|---:|---:|---:|---:|---:|---:|
| **Strict (Exact Match)** | Micro | 154 | 46 | 73 | 77.00% (`154/200`) | 67.84% (`154/227`) | **72.13%** |
| **Strict (Exact Match)** | Macro | 154 | 46 | 73 | 78.31% | 67.23% | **70.82%** |
| **Normalized (Synonym-Aware)** | Micro | 172 | 28 | 55 | 86.00% (`172/200`) | 75.77% (`172/227`) | **80.56%** |
| **Normalized (Synonym-Aware)** | Macro | 172 | 28 | 55 | 87.65% | 74.93% | **79.07%** |

- **Required Skill Recall (Normalized)**: **85.88%** (`152 / 177`; `25` missed)
- **Optional Skill Recall (Normalized)**: **40.00%** (`20 / 50`; `30` missed)

Detailed breakdown: [`reports/evaluation_results.md`](reports/evaluation_results.md).

---

## 5. Three Failure Patterns (83 Post-Normalization Errors)

1. **Out-of-Taxonomy Behavioral Predictions (`16` FPs across 16 JDs)**: Predicted soft skills absent from `skill_taxonomy.csv` (`Leadership`: 7, `Problem Solving`: 3, `Teamwork`: 3, `Communication`: 2, `Time Management`: 1), e.g., `Leadership` in `JD003`, `Communication` in `JD023`, `Problem Solving` in `JD046`.
2. **Unsupported Approved-Skill Predictions (`12` FPs across 12 JDs)**: Predicted valid taxonomy skills absent from posting text (`SAP`: 4, `Kubernetes`: 3, `Blockchain`: 3, unsupported `Machine Learning`: 2), e.g., `SAP` in `JD004`, `Kubernetes` in `JD007`, `Blockchain` in `JD030`.
3. **Missing Skill Extraction (`55` FNs across 38 JDs)**: Omitted **25 required skills** (`14.12%` miss rate, e.g., `Git` in `JD003`, `Interviewing` and `HR Operations` in `JD010`) and **30 optional skills** (`60.00%` miss rate, e.g., `Data Cleaning` in `JD001`).

Full diagnosis: [`reports/failure_analysis.md`](reports/failure_analysis.md).

---

## 6. Recommended Improvement *(Proposed, Not Yet Implemented)*

**Evidence-Grounded, Taxonomy-Constrained Skill Extraction**: Restrict outputs strictly to the 54 canonical taxonomy skills, require a verbatim supporting text snippet per predicted skill (excluding company metadata and boilerplate), separate mandatory and optional extraction slots, apply controlled synonym normalization, and deterministically reject unsupported predictions.

**Validation Plan**: Evaluate against the baseline on a role-stratified **40-development / 10-holdout** split of `merged_annotations.csv` using the same taxonomy and methodology, comparing strict/normalized P/R/F1, required/optional recall, and FP/FN reductions. *(No experimental results exist yet for the proposed pipeline.)*

---

## 7. Repository Structure

```text
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── job_descriptions.csv
│   │   └── skill_taxonomy.csv
│   └── annotated/
│       ├── annotation_template.csv
│       ├── merged_annotations.csv
│       └── batches/
│           ├── batch_01.csv ... batch_05.csv
├── src/
│   ├── data_inspection.py
│   ├── create_annotation_template.py
│   ├── evaluate_annotations.py
│   ├── analyze_failures.py
│   └── annotation/
│       └── annotate_batch_01.py ... annotate_batch_05.py
├── results/
│   ├── overall_metrics.csv
│   └── per_job_metrics.csv
└── reports/
    ├── dataset_profile.md
    ├── evaluation_methodology.md
    ├── evaluation_results.md
    ├── failure_analysis.md
    ├── complete_project_explanation.md
    ├── submission_summary.md
    └── submission_summary.pdf
```

---

## 8. Installation & Execution Instructions

Run all commands from the project root directory.

### Install Dependencies
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Run Pipeline Scripts
```bash
# 1. Inspect raw datasets and regenerate reports/dataset_profile.md
python src/data_inspection.py

# 2. Validate batches, merge annotations, compute metrics, and regenerate results + reports/evaluation_results.md
python src/evaluate_annotations.py

# 3. Print failure-pattern and synonym diagnostics to stdout
python src/analyze_failures.py
```

*(Note: `src/create_annotation_template.py` and `src/annotation/annotate_batch_01.py`–`05.py` are preserved for provenance; do not re-run them unless regenerating template or batch CSVs from scratch.)*

---

## 9. Output Files

- **Numeric Results**: [`results/overall_metrics.csv`](results/overall_metrics.csv), [`results/per_job_metrics.csv`](results/per_job_metrics.csv)
- **Merged Ground Truth**: [`data/annotated/merged_annotations.csv`](data/annotated/merged_annotations.csv)
- **Reports**: [`reports/dataset_profile.md`](reports/dataset_profile.md), [`reports/evaluation_methodology.md`](reports/evaluation_methodology.md), [`reports/evaluation_results.md`](reports/evaluation_results.md), [`reports/failure_analysis.md`](reports/failure_analysis.md), [`reports/complete_project_explanation.md`](reports/complete_project_explanation.md)
- **Submission Summaries**: [`reports/submission_summary.pdf`](reports/submission_summary.pdf), [`reports/submission_summary.md`](reports/submission_summary.md)

---

## 10. AI-Tool Usage Disclosure

AI-assisted tools were used during the development of this project:

- **Tools Used**: **Antigravity IDE** and **ChatGPT**.
- **AI-Assisted Tasks**:
  - **Code Scaffolding & Automation**: Assisting with generating and refactoring the Python/Pandas scripts (`src/data_inspection.py`, `src/create_annotation_template.py`, `src/annotation/annotate_batch_01.py`–`05.py`, `src/evaluate_annotations.py`, `src/analyze_failures.py`) and automated CSV/set-consistency validation checks.
  - **Methodology & Documentation Drafting**: Structuring [`reports/evaluation_methodology.md`](reports/evaluation_methodology.md), drafting sections of [`reports/failure_analysis.md`](reports/failure_analysis.md) and [`reports/submission_summary.md`](reports/submission_summary.md), and formatting project documentation.
  - **Annotation Assistance & Result Interpretation**: Generating initial annotation drafts across the five 10-row batches and assisting with interpretation of micro/macro metrics and failure patterns.
- **Review & Verification**: Deterministic Python validation scripts verified row counts (`50`), taxonomy compliance (`54` skills), verbatim preservation of source descriptions and `original_model_tags`, exact set-consistency identities, and metric recomputation against the supplied dataset. Because batch annotations were prepared with AI assistance across the five batches, exact per-row human review effort cannot be separated independently from the recorded batch scripts; all outputs are grounded in and checked against the supplied job description texts.
