# Complete Technical Documentation: Job Description Skill Evaluator

This document provides a complete, implementation-grounded technical guide to the **Job Description Skill Evaluator** project. Every explanation, code snippet, metric, and dataset example below is taken directly from the repository's source files, CSV datasets, generated results, and reports.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Folder Structure & Architecture](#2-folder-structure--architecture)
3. [Complete File-by-File Reference](#3-complete-file-by-file-reference)
4. [Dataset Explanation](#4-dataset-explanation)
5. [Python Source Code Explanation: Main Pipeline Scripts](#5-python-source-code-explanation-main-pipeline-scripts)
6. [Python Source Code Explanation: Annotation Scripts](#6-python-source-code-explanation-annotation-scripts)
7. [End-to-End Execution Flow](#7-end-to-end-execution-flow)
8. [Evaluation Methodology](#8-evaluation-methodology)
9. [Evaluation Metrics Explained](#9-evaluation-metrics-explained)
10. [Failure Analysis](#10-failure-analysis)
11. [Proposed Improvement](#11-proposed-improvement)
12. [How to Run the Project](#12-how-to-run-the-project)
13. [Interview Preparation & Verified Limitations](#13-interview-preparation--verified-limitations)

---

## 1. Project Overview

### What Problem Does This Project Solve?
Job platforms often use automated AI/NLP tagging models to read raw, unstructured job descriptions and extract structured skill labels (such as `Python`, `SQL`, or `Figma`). Those extracted tags power search filters, job recommendations, and candidate-job matching.

When a tagging model makes mistakes—by inventing skills that are not in the job post, outputting generic soft skills that do not exist in the platform's skill taxonomy, missing explicitly requested skills, or using inconsistent naming variants like `JS` instead of `JavaScript`—candidate-job matching becomes noisy and unreliable.

This project solves the **model auditing and evaluation problem**: it measures *how accurately* an existing skill-tagging model's predictions match what each job description actually asks for, and diagnoses *why* and *where* the model fails.

### What Does an AI Skill-Tagging Model Do?
An AI skill-tagging model takes a job posting's text as input and predicts a list of skill tags (stored here in the `model_tags` column of `data/raw/job_descriptions.csv`). For example, given a Backend Developer posting that mentions Docker, REST APIs, PostgreSQL, Node.js, Git, and Python, the model outputs a semicolon-separated string of predicted tags such as `REST APIs; PostgreSQL; Node; Leadership; Docker`.

### Why Do We Need to Evaluate an AI Model?
Without systematic evaluation against manually verified ground truth:
- You cannot tell whether a model is hallucinating unrelated skills or omitting critical requirements.
- A single surface-level metric (like raw exact-match accuracy) can confuse harmless formatting differences (e.g., `Excel` vs. `Microsoft Excel`) with real conceptual errors.
- You cannot tell whether the model performs equally well on **required** core skills versus **optional** ("nice to have") skills.

### Project Objective
The objective of **Job Description Skill Evaluator** is to:
1. Inspect and validate a 50-posting job description dataset (`JD001`–`JD050`) and a 54-skill canonical taxonomy.
2. Establish strict, evidence-based ground-truth annotations separating required and optional skills.
3. Evaluate the existing model's `model_tags` using both **Strict (Exact Match)** and **Normalized (Synonym-Aware)** Precision, Recall, and F1 (both micro-averaged and macro-averaged).
4. Categorize remaining errors into concrete failure patterns and design a testable improvement proposal.

### Inputs and Outputs
- **Inputs**:
  - `data/raw/job_descriptions.csv` — 50 job descriptions with raw `model_tags` predictions from an external tagging model.
  - `data/raw/skill_taxonomy.csv` — 54 canonical approved skills.
  - Manually reviewed, evidence-grounded annotations stored in `src/annotation/annotate_batch_01.py` through `annotate_batch_05.py` and exported to `data/annotated/batches/batch_01.csv`–`batch_05.csv`.
- **Outputs**:
  - `data/annotated/annotation_template.csv` — 50-row blank annotation template preserving original JDs and predictions.
  - `data/annotated/merged_annotations.csv` — validated 50-row ground-truth dataset combining all 5 batches.
  - `results/per_job_metrics.csv` — strict, normalized, and category metrics for each of the 50 job descriptions.
  - `results/overall_metrics.csv` — aggregate micro, macro, and required/optional recall metrics.
  - `reports/dataset_profile.md`, `reports/evaluation_methodology.md`, `reports/evaluation_results.md`, and `reports/failure_analysis.md`.

### Existing AI Model vs. Our Evaluation Pipeline
> **Important Distinction**: We did **not** build, train, or run the underlying AI skill-extraction model. Its predictions already exist as static strings inside the `model_tags` column of `data/raw/job_descriptions.csv`. Our Python codebase is an **evaluation and auditing pipeline** that inspects those predictions, validates manually created ground-truth annotations, computes evaluation metrics, and analyzes failure patterns.

---

## 2. Folder Structure & Architecture

```text
job-description-skill-evaluator/
│
├── README.md
├── requirements.txt
│
├── data/
│   ├── raw/
│   │   ├── job_descriptions.csv
│   │   └── skill_taxonomy.csv
│   │
│   └── annotated/
│       ├── annotation_template.csv
│       ├── merged_annotations.csv
│       └── batches/
│           ├── batch_01.csv
│           ├── batch_02.csv
│           ├── batch_03.csv
│           ├── batch_04.csv
│           └── batch_05.csv
│
├── src/
│   ├── data_inspection.py
│   ├── create_annotation_template.py
│   ├── evaluate_annotations.py
│   ├── analyze_failures.py
│   └── annotation/
│       ├── annotate_batch_01.py
│       ├── annotate_batch_02.py
│       ├── annotate_batch_03.py
│       ├── annotate_batch_04.py
│       └── annotate_batch_05.py
│
├── results/
│   ├── overall_metrics.csv
│   └── per_job_metrics.csv
│
└── reports/
    ├── dataset_profile.md
    ├── evaluation_methodology.md
    ├── evaluation_results.md
    └── failure_analysis.md
```

### Folder Roles and Separation of Concerns

| Folder | Purpose | Why Kept Separate |
|---|---|---|
| `data/raw/` | Immutable source datasets (`job_descriptions.csv`, `skill_taxonomy.csv`). | Prevents accidental edits to original inputs; every script reads from here without writing back. |
| `data/annotated/` | Ground-truth workflow files: empty template, 5 batch CSVs (`batches/`), and validated `merged_annotations.csv`. | Separates human-reviewed label artifacts from raw source inputs and computed metric outputs. |
| `src/` | Core Python pipeline scripts (`data_inspection.py`, `create_annotation_template.py`, `evaluate_annotations.py`, `analyze_failures.py`). | Keeps executable logic modular and independent of data files. |
| `src/annotation/` | Five batch-specific annotation & verification scripts (`annotate_batch_01.py`–`05.py`). | Isolates incremental 10-row batch labeling and assertions from the main evaluation pipeline. |
| `results/` | Machine-readable CSV outputs (`overall_metrics.csv`, `per_job_metrics.csv`). | Allows downstream tools, spreadsheets, or dashboards to consume numerical metrics without parsing Markdown. |
| `reports/` | Human-readable Markdown documentation and analytical reports. | Separates narrative methodology, profiles, and failure analysis from raw numbers and code. |

Separating **raw data**, **annotations**, **source code**, **numeric results**, and **reports** ensures reproducibility: you can delete `results/` and `reports/dataset_profile.md` / `reports/evaluation_results.md` and regenerate them deterministically without ever risking corruption of `data/raw/`.

---

## 3. Complete File-by-File Reference

### Root Files

#### `README.md`
1. **What it is**: The main project overview and quick-start guide.
2. **Why created**: To give developers, reviewers, and interviewers a single entry point describing the system, metrics, structure, and CLI commands.
3. **Contents**: Project overview, key features, tech stack, headline normalized metrics table, 3 identified issues, proposed improvement summary, folder tree, CLI commands, dataset summary, and development note on AI-assisted tooling.
4. **Role**: Top-level entry documentation.
5. **Interacts with**: References `requirements.txt`, `src/*.py`, `data/raw/*.csv`, `results/*.csv`, and `reports/*.md`.
6. **If removed**: Code execution is unaffected, but users lose the central setup and project guide.

#### `requirements.txt`
1. **What it is**: Python dependency manifest.
2. **Why created**: To pin the minimum required library version for reproducible environments.
3. **Contents**: Single line: `pandas>=2.0.0`. (All other imports—`pathlib`, `argparse`, `logging`, `re`, `difflib`, `sys`, `typing`—are in Python's standard library.)
4. **Role**: Environment setup specification.
5. **Interacts with**: Used by `pip install -r requirements.txt`; required by all 9 Python scripts in `src/`.
6. **If removed**: Scripts still run if `pandas` is already installed, but fresh environments cannot install dependencies via `pip install -r requirements.txt`.

---

### `data/raw/` Files

#### `data/raw/job_descriptions.csv`
1. **What it is**: The source dataset of 50 job descriptions with existing model predictions.
2. **Why created**: Serves as the immutable input corpus being audited.
3. **Contents**: 50 rows (`JD001`–`JD050`) across 5 columns (`jd_id`, `title`, `company`, `description`, `model_tags`).
4. **Role**: Ground-source input for inspection, template creation, batch verification, and final evaluation.
5. **Interacts with**: Read by `src/data_inspection.py`, `src/create_annotation_template.py`, `src/annotation/annotate_batch_02.py`–`05.py`, and `src/evaluate_annotations.py`.
6. **If removed**: Almost every script in the project fails with `FileNotFoundError`.

#### `data/raw/skill_taxonomy.csv`
1. **What it is**: The canonical list of 54 approved technical and functional skills.
2. **Why created**: Defines the closed vocabulary against which predictions and ground-truth labels are validated.
3. **Contents**: Header `skill` followed by 54 alphabetical skill names (`AWS` through `Zendesk`).
4. **Role**: Single source of truth for taxonomy validation.
5. **Interacts with**: Read by all 9 Python scripts in `src/` and `src/annotation/`.
6. **If removed**: Every Python script in the repository fails with `FileNotFoundError`.

---

### `data/annotated/` Files

#### `data/annotated/annotation_template.csv`
1. **What it is**: A 50-row, 13-column CSV pre-filled with source job fields and empty annotation columns.
2. **Why created**: Provides a standardized schema for ground-truth labeling without altering raw columns.
3. **Contents**: All 50 rows from `job_descriptions.csv`, `model_tags` renamed to `original_model_tags`, and 8 empty columns (`required_skills`, `optional_skills`, `normalized_model_tags`, `correct_tags`, `wrong_tags`, `missing_required_skills`, `missing_optional_skills`, `evidence_notes`).
4. **Role**: Structural bridge between raw data and Batch 1–5 annotation.
5. **Interacts with**: Generated by `src/create_annotation_template.py`; read by `src/annotation/annotate_batch_01.py`.
6. **If removed**: `annotate_batch_01.py` fails unless `create_annotation_template.py` is run first; `evaluate_annotations.py` and `analyze_failures.py` still run because they read batch files and `merged_annotations.csv`.

#### `data/annotated/batches/batch_01.csv` through `batch_05.csv`
1. **What they are**: Five 10-row CSV files containing manually reviewed ground-truth labels and evidence notes (`batch_01.csv`: `JD001`–`JD010`, ..., `batch_05.csv`: `JD041`–`JD050`).
2. **Why created**: Splitting 50 JDs into 5 batches of 10 makes manual verification manageable and auditable.
3. **Contents**: Identical 13-column schema with every annotation field populated and validated.
4. **Role**: Authoritative batch-level inputs merged into the final evaluation dataset.
5. **Interacts with**: Produced by `src/annotation/annotate_batch_01.py`–`05.py` (`batch_01.csv` is also read by `annotate_batch_02.py`–`05.py` for column order); merged by `src/evaluate_annotations.py`.
6. **If removed**: `evaluate_annotations.py` fails validation (`Missing batch file`) and halts metric computation.

#### `data/annotated/merged_annotations.csv`
1. **What it is**: The validated 50-row ground-truth dataset combining `batch_01.csv` through `batch_05.csv`.
2. **Why created**: Provides a single verified CSV for metric computation and error analysis.
3. **Contents**: All 50 annotated rows (`JD001`–`JD050`) across the 13 schema columns.
4. **Role**: Central ground-truth artifact.
5. **Interacts with**: Written by `src/evaluate_annotations.py`; read by `src/analyze_failures.py`.
6. **If removed**: `analyze_failures.py` fails with `FileNotFoundError`, though `evaluate_annotations.py` can regenerate it from `batches/`.

---

### `src/` and `src/annotation/` Files

#### `src/data_inspection.py`
1. **What it is**: Dataset profiling and preliminary data-quality script.
2. **Why created**: To inspect schema, nulls, duplicates, tag distributions, naming variations, and unpredicted skills before building the evaluation methodology.
3. **Contents**: CSV loader, skill/JD inspection functions, heuristic variation detector, console printer, Markdown generator, and CLI (`argparse`).
4. **Role**: Exploratory data profiling.
5. **Interacts with**: Reads `data/raw/skill_taxonomy.csv` and `data/raw/job_descriptions.csv`; writes `reports/dataset_profile.md`.
6. **If removed**: Exploratory profiling cannot be re-run, though metric evaluation and failure analysis still work.

#### `src/create_annotation_template.py`
1. **What it is**: Template generator for manual annotation.
2. **Why created**: To safely copy source columns and initialize the 8 blank evaluation columns.
3. **Contents**: Input validation, DataFrame builder, and CSV exporter.
4. **Role**: Prepares `data/annotated/annotation_template.csv`.
5. **Interacts with**: Reads `data/raw/skill_taxonomy.csv` and `data/raw/job_descriptions.csv`; writes `data/annotated/annotation_template.csv`.
6. **If removed**: The template cannot be regenerated automatically, though existing batch CSVs and evaluation still work.

#### `src/annotation/annotate_batch_01.py` through `annotate_batch_05.py`
1. **What they are**: Batch population and consistency-verification scripts for `JD001`–`JD050`.
2. **Why created**: To encode the manually reviewed annotations in versionable Python, run strict `assert` checks on every row, and export `batch_01.csv`–`batch_05.csv`.
3. **Contents**: Hardcoded `BATCH_0X_ANNOTATIONS` dictionaries (created via manual review against JD text), builder functions, and consistency assertions.
4. **Role**: Enforce zero-error batch generation.
5. **Interacts with**: Read `skill_taxonomy.csv`, `annotation_template.csv` (Batch 1) or `job_descriptions.csv` + `batch_01.csv` (Batches 2–5); write `data/annotated/batches/batch_01.csv`–`05.csv`.
6. **If removed**: Batch CSVs could not be regenerated from scripts, though existing CSVs in `batches/` would still allow `evaluate_annotations.py` to run.

#### `src/evaluate_annotations.py`
1. **What it is**: The core validation, merging, and metric calculation engine.
2. **Why created**: To verify integrity across all 50 annotations and deterministically compute strict, normalized, micro, macro, and category metrics.
3. **Contents**: Batch merger, integrity/taxonomy/set-consistency validator, per-JD and overall metric calculators, validation failure reporter, and Markdown report generator.
4. **Role**: Heart of the evaluation pipeline.
5. **Interacts with**: Reads `skill_taxonomy.csv`, `job_descriptions.csv`, `batch_01.csv`–`05.csv`; writes `merged_annotations.csv`, `per_job_metrics.csv`, `overall_metrics.csv`, `evaluation_results.md` (or `reports/validation_report.md` on failure).
6. **If removed**: Evaluation metrics and merged ground truth cannot be validated or recomputed.

#### `src/analyze_failures.py`
1. **What it is**: Diagnostic script for error-pattern and synonym-impact analysis.
2. **Why created**: To extract exact error counts, affected JD IDs, list-length breakdowns, optional-cue miss rates, and synonym mappings from validated evaluation outputs.
3. **Contents**: Analysis functions for Patterns 1, 2, 3, and synonym mappings, plus stdout summary printer.
4. **Role**: Quantitative error diagnosis backing `reports/failure_analysis.md`.
5. **Interacts with**: Reads `skill_taxonomy.csv`, `merged_annotations.csv`, `per_job_metrics.csv`, and `overall_metrics.csv`; prints to stdout.
6. **If removed**: Error counts cannot be re-queried via CLI, though `reports/failure_analysis.md` preserves the documented findings.

---

### `results/` Files

#### `results/overall_metrics.csv`
1. **What it is**: 6-row summary table of dataset-wide metrics.
2. **Why created**: Provides clean machine-readable aggregate metrics.
3. **Contents**: Strict Micro, Strict Macro, Normalized Micro, Normalized Macro, Required Skill Recall, and Optional Skill Recall rows.
4. **Role**: Official aggregate benchmark results.
5. **Interacts with**: Written by `src/evaluate_annotations.py`; read by `src/analyze_failures.py`.
6. **If removed**: `analyze_failures.py` fails with `FileNotFoundError`, but `evaluate_annotations.py` regenerates it.

#### `results/per_job_metrics.csv`
1. **What it is**: 50-row table with strict, normalized, required, and optional metrics for every JD (`JD001`–`JD050`).
2. **Why created**: Enables per-posting error inspection and macro-average verification.
3. **Contents**: 20 columns including `jd_id`, `title`, `strict_tp/fp/fn/precision/recall/f1`, `normalized_tp/fp/fn/precision/recall/f1`, and `required_skill_*` / `optional_skill_*`.
4. **Role**: Granular per-JD evaluation output.
5. **Interacts with**: Written by `src/evaluate_annotations.py`; read by `src/analyze_failures.py`.
6. **If removed**: `analyze_failures.py` fails with `FileNotFoundError`, and `evaluate_annotations.py` regenerates it.

---

### `reports/` Files

#### `reports/dataset_profile.md`
1. **What it is**: Auto-generated Markdown report from `src/data_inspection.py`.
2. **Why created**: Documents baseline dataset completeness, role/company distribution, 61 unique predicted tags, 8 naming variations, 5 soft skills, and 6 unpredicted skills.
3. **Interacts with**: Generated by `src/data_inspection.py`.
4. **If removed**: Can be regenerated by running `python src/data_inspection.py`.

#### `reports/evaluation_methodology.md`
1. **What it is**: Formal specification of annotation rules, TP/FP/FN definitions, required vs. optional cues, the 8-entry controlled synonym table, edge-case rules, schema, and metric formulas.
2. **Why created**: Ensures consistent human annotation and unambiguous metric calculation.
3. **Interacts with**: Referenced by `src/annotation/annotate_batch_01.py`–`05.py`, `src/evaluate_annotations.py`, and `reports/failure_analysis.md`.
4. **If removed**: Scripts still execute, but the formal annotation policy and formulas would be undocumented.

#### `reports/evaluation_results.md`
1. **What it is**: Auto-generated Markdown evaluation summary produced by `src/evaluate_annotations.py`.
2. **Why created**: Presents strict vs. normalized metrics, category recall, and analytical observations in a human-readable table format.
3. **Interacts with**: Generated by `src/evaluate_annotations.py`.
4. **If removed**: Can be regenerated by running `python src/evaluate_annotations.py`.

#### `reports/failure_analysis.md`
1. **What it is**: Curated technical diagnosis report detailing the 3 error patterns (83 post-normalization errors), synonym gains, the proposed Evidence-Grounded, Taxonomy-Constrained extraction architecture, and the planned 40/10 validation split.
2. **Why created**: Connects quantitative evaluation metrics to root-cause hypotheses and actionable engineering recommendations.
3. **Interacts with**: Grounded in outputs from `src/analyze_failures.py`, `data/raw/skill_taxonomy.csv`, `data/annotated/merged_annotations.csv`, and `reports/evaluation_methodology.md`.
4. **If removed**: Pipeline scripts still run, but the written failure analysis and improvement proposal are lost (not auto-generated by any script).

---

## 4. Dataset Explanation

### A. `data/raw/job_descriptions.csv`
- **Dimensions**: **50 rows** (`JD001`–`JD050`) and **5 columns**, with **0 nulls** and **0 duplicate IDs**.
- **Scope**: Covers 10 standardized job titles (5 postings each: `Data Analyst Intern`, `Frontend Developer Intern`, `Backend Developer Intern`, `Content Writer Intern`, `Marketing Intern`, `UI/UX Design Intern`, `Finance Intern`, `Machine Learning Intern`, `Customer Support Intern`, `HR Intern`) across 10 synthetic companies (`Pebble Health`, `Kite Learning`, `Tarang Media`, `Kosha Fintech`, `Orbit Logistics`, `Saffron Foods`, `Vayu Mobility`, `Lumen Cloud Systems`, `Brightlane Retail`, `Nimbus AI Labs`).
- **Columns**:
  - `jd_id`: Unique string identifier (`JD001` through `JD050`).
  - `title`: Standardized role title (e.g., `Backend Developer Intern`).
  - `company`: Hiring organization name (e.g., `Vayu Mobility`).
  - `description`: Full natural-language posting including role overview, required skills clause, optional skill clause, boilerplate sentence (`"Good communication matters in this team."`), and stipend.
  - `model_tags`: Semicolon-delimited (`; `) skill tags predicted by the external AI model (**200 total tag instances**, **61 unique tag strings**, 1–7 tags per posting, mean 4.00).

**Actual Example Row (`JD003`)**:
```csv
JD003,Backend Developer Intern,Vayu Mobility,"Join Vayu Mobility as a Backend Developer Intern for 6 months (remote). You will build and test the APIs behind the app. You must be comfortable with Docker, REST APIs, PostgreSQL, Node.js and Git. Bonus if you have used Python. Good communication matters in this team. Stipend: Rs 8,000 a month.",REST APIs; PostgreSQL; Node; Leadership; Docker
```
Notice how rich this single row is for evaluation:
- Mandatory skills explicitly listed: `Docker`, `REST APIs`, `PostgreSQL`, `Node.js`, `Git`.
- Optional skill explicitly listed: `Python` (`"Bonus if you have used Python."`).
- Model predictions (`model_tags`): `REST APIs; PostgreSQL; Node; Leadership; Docker` — which includes 3 exact matches, 1 shorthand variant (`Node` → `Node.js`), 1 out-of-taxonomy soft skill (`Leadership`), and 2 omissions (`Git` required, `Python` optional).

### B. `data/raw/skill_taxonomy.csv`
- **What is a skill taxonomy?**: A controlled, standardized list of allowed skill names. Instead of letting tags vary freely (`JS` vs. `JavaScript`, `Excel` vs. `Microsoft Excel`, or vague soft traits), every valid tag maps to one official canonical name.
- **Why needed**: Without an approved taxonomy, search filters break, duplicate tags fragment candidate pools, and soft-skill noise pollutes technical job profiles.
- **Contents**: **54 canonical skills** (1 column named `skill`, 0 nulls, 0 duplicates).
  - **Technical / Engineering examples**: `AWS`, `Blockchain`, `C++`, `CSS`, `Docker`, `Git`, `HTML`, `Java`, `JavaScript`, `Kubernetes`, `Machine Learning`, `Node.js`, `Pandas`, `PostgreSQL`, `PyTorch`, `Python`, `R`, `REST APIs`, `React`, `SQL`, `TypeScript`.
  - **Analytics / Design / Professional / Domain examples**: `Accounting`, `Canva`, `Content Writing`, `Copy Editing`, `Copywriting`, `Customer Support`, `Data Cleaning`, `Design Systems`, `Email Marketing`, `Figma`, `Financial Modelling`, `GST`, `Google Analytics`, `HR Operations`, `Interviewing`, `Jira`, `Looker`, `Microsoft Excel`, `Power BI`, `Prototyping`, `Recruiting`, `Research`, `SAP`, `SEO`, `Social Media Marketing`, `Statistics`, `Tableau`, `Tally`, `User Research`, `Wireframing`, `WordPress`, `Written English`, `Zendesk`.
- **Treatment of out-of-taxonomy predictions**: Predictions like `Leadership`, `Teamwork`, `Communication`, `Problem Solving`, and `Time Management` do not exist in `skill_taxonomy.csv`. Under `reports/evaluation_methodology.md`, they are never added to ground truth and are always classified as **Wrong Tags (False Positives)**—unless a non-exact tag is one of the 8 controlled surface-form variants supported by the job description text.

### C. Annotation Datasets
1. **`data/annotated/annotation_template.csv`**: 50 rows × 13 columns. Copies `jd_id`, `title`, `company`, `description` and renames `model_tags` to `original_model_tags`, leaving the 8 annotation columns empty.
2. **`data/annotated/batches/batch_01.csv` to `batch_05.csv`**: 5 files × 10 rows each (`batch_01.csv`: `JD001`–`JD010`, `batch_02.csv`: `JD011`–`JD020`, `batch_03.csv`: `JD021`–`JD030`, `batch_04.csv`: `JD031`–`JD040`, `batch_05.csv`: `JD041`–`JD050`).
3. **`data/annotated/merged_annotations.csv`**: 50 rows × 13 columns produced by `src/evaluate_annotations.py` concatenating `batch_01.csv` through `batch_05.csv` in order after passing all validation checks.

#### All 13 Columns Verified in the CSVs

| # | Column Name | Meaning & Source |
|---|---|---|
| 1 | `jd_id` | Unique posting ID (`JD001`–`JD050`) from `job_descriptions.csv`. |
| 2 | `title` | Job title from `job_descriptions.csv`. |
| 3 | `company` | Company name from `job_descriptions.csv`. |
| 4 | `description` | Verbatim job description text from `job_descriptions.csv`. |
| 5 | `required_skills` | Ground-truth mandatory skills from `skill_taxonomy.csv` (`; `-delimited). |
| 6 | `optional_skills` | Ground-truth optional/bonus skills from `skill_taxonomy.csv` (`; `-delimited). |
| 7 | `original_model_tags` | Verbatim `model_tags` from `job_descriptions.csv` (never edited). |
| 8 | `normalized_model_tags` | Context-verified normalized model tags (`; `-delimited), keeping unmapped/wrong tags unchanged. |
| 9 | `correct_tags` | Predicted normalized tags that match `required_skills ∪ optional_skills` (True Positives). |
| 10 | `wrong_tags` | Predicted normalized tags not supported by `required_skills ∪ optional_skills` (False Positives). |
| 11 | `missing_required_skills` | Skills in `required_skills` absent from `normalized_model_tags` (Required False Negatives). |
| 12 | `missing_optional_skills` | Skills in `optional_skills` absent from `normalized_model_tags` (Optional False Negatives). |
| 13 | `evidence_notes` | Verbatim quotes and concise justification for required/optional labels, normalizations, errors, and edge cases. |

**How 5 batches become 1 merged dataset**: `load_and_merge_batches()` in `src/evaluate_annotations.py` loops over `batch_01.csv` through `batch_05.csv`, checks each has 10 rows, exact 13-column order, and expected sequential IDs (`JD001`–`JD010`, etc.), concatenates them with `pd.concat(batch_dfs, ignore_index=True)`, validates every row against `job_descriptions.csv` and `skill_taxonomy.csv`, and exports `data/annotated/merged_annotations.csv`.

---

## 5. Python Source Code Explanation: Main Pipeline Scripts

All scripts use `pathlib.Path` to compute paths relative to the project root so they run reliably regardless of where the interpreter is launched, as long as the repository directory tree is intact.

---

### Script 1: `src/data_inspection.py` (735 lines)

- **Responsibility**: Loads raw datasets, checks structural integrity (missing values, duplicates, whitespace), computes tag frequency/distributions, flags preliminary naming variants and unlisted tags, prints an executive console summary, and writes `reports/dataset_profile.md`.
- **Inputs**: `data/raw/skill_taxonomy.csv`, `data/raw/job_descriptions.csv` (overridable via `--skills`, `--jobs`).
- **Outputs**: `reports/dataset_profile.md` (overridable via `--output`) + stdout logs/summary.
- **Execution Sequence**: `main()` parses CLI args → calls `run_inspection()` → `load_csv_dataset()` (twice) → `inspect_approved_skills()` → `inspect_job_descriptions()` → `analyze_data_quality()` → `print_console_summary()` → `generate_markdown_profile()`.

#### Functions in `src/data_inspection.py`

1. **`load_csv_dataset(file_path, expected_columns=None)`**:
   Checks `file_path.exists()`, reads CSV with `pd.read_csv()`, catches `EmptyDataError` / `ParserError`, verifies non-empty DataFrame and presence of `expected_columns`.
2. **`inspect_approved_skills(df_skills, skill_column="skill")`**:
   Counts total rows, nulls (`.isnull().sum()`), empty strings after `.str.strip()`, whitespace-padded entries, duplicates (`.duplicated().sum()`), and returns sorted unique skills.
3. **`inspect_job_descriptions(df_jobs)`**:
   Checks column dtypes, null counts, duplicate `jd_id`s, splits `model_tags` by `";"`, builds `per_job_tags` and `per_job_details`, and calculates min/max/mean/median/distribution of tag counts per JD plus `tag_frequency`, `title_distribution`, and `company_distribution`.
4. **`analyze_data_quality(skills_info, jobs_info)`**:
   Uses Python `set` intersection and difference to find `exact_matches`, `non_exact_tags`, and `unpredicted_approved_skills`. Inside it, helper `normalize_term(s)` strips punctuation and lowercases text, and each non-exact tag is categorized using `known_soft_skills`, an exploratory `abbreviation_map` (8 variants), normalized lookup, or `difflib.get_close_matches(..., cutoff=0.7)`. *(Note: exploratory only—no correctness scoring or fuzzy auto-mapping is performed for evaluation.)*
5. **`print_console_summary(skills_info, jobs_info, quality_info)`**:
   Formats Parts A, B, and C cleanly to stdout.
6. **`generate_markdown_profile(skills_info, jobs_info, quality_info, output_path)`**:
   Creates parent directory if needed and writes the 8-section `reports/dataset_profile.md` report.
7. **`run_inspection(skills_csv_path, jobs_csv_path, output_md_path)`**:
   Orchestrates the inspection steps and logs progress via Python's `logging` module.
8. **`main()`**:
   Resolves `default_root = Path(__file__).resolve().parent.parent`, defines `--skills`, `--jobs`, and `--output` CLI flags using `argparse`, and executes `run_inspection()` inside a `try/except` block (`SystemExit(1)` on failure).

#### Code Excerpt Explained (`analyze_data_quality`, lines 251–263)
```python
approved_skills_set: set[str] = set(skills_info["skills_list"])
predicted_tags_set: set[str] = set(jobs_info["unique_predicted_tags"])
...
exact_matches = sorted(list(predicted_tags_set.intersection(approved_skills_set)))
non_exact_tags = sorted(list(predicted_tags_set.difference(approved_skills_set)))
unpredicted_approved_skills = sorted(list(approved_skills_set.difference(predicted_tags_set)))
```
- Converting lists to Python `set` objects lets us compare vocabularies mathematically in one step:
  - `.intersection()` finds tags in *both* sets (48 exact matches).
  - `predicted.difference(approved)` finds tags output by the model that are *not* exact taxonomy names (13 tags).
  - `approved.difference(predicted)` finds approved skills *never* output by the model (6 skills).

---

### Script 2: `src/create_annotation_template.py` (93 lines)

- **Responsibility**: Generates the blank 50-row, 13-column ground-truth annotation template while preserving raw JD text and `model_tags`.
- **Inputs**: `data/raw/skill_taxonomy.csv`, `data/raw/job_descriptions.csv`.
- **Outputs**: `data/annotated/annotation_template.csv`.
- **Execution Sequence**: `main()` → `load_input_datasets()` → `build_annotation_template()` → `save_annotation_template()`.

#### Functions in `src/create_annotation_template.py`

1. **`load_input_datasets(skills_path, jobs_path)`**:
   Verifies both files exist, reads them with `pd.read_csv()`, and checks that `"skill"` is in `skills_df` and `["jd_id", "title", "company", "description", "model_tags"]` are in `jobs_df`.
2. **`build_annotation_template(jobs_df)`**:
   Constructs a new `pd.DataFrame` copying `jd_id`, `title`, `company`, `description`, mapping `jobs_df["model_tags"]` to `original_model_tags`, and initializing the 8 annotation columns to `""`.
3. **`save_annotation_template(template_df, output_path)`**:
   Creates `output_path.parent` and writes CSV with `index=False, encoding="utf-8"`.
4. **`main()`**:
   Resolves `project_root`, runs the 3 steps inside `try/except`, and prints the count of unique skills and saved template dimensions.

#### Code Excerpt Explained (`build_annotation_template`, lines 41–57)
```python
    template_df = pd.DataFrame({
        "jd_id": jobs_df["jd_id"],
        "title": jobs_df["title"],
        "company": jobs_df["company"],
        "description": jobs_df["description"],
        "required_skills": "",
        "optional_skills": "",
        "original_model_tags": jobs_df["model_tags"],
        "normalized_model_tags": "",
        ...
    })
```
Passing a dictionary of Pandas `Series` objects (`jobs_df[...]`) alongside scalar empty strings `""` automatically broadcasts `""` across all 50 rows. Setting `index=False` during `to_csv()` prevents Pandas from writing an unwanted `0, 1, 2...` index column.

---

### Script 3: `src/evaluate_annotations.py` (544 lines)

- **Responsibility**: Merges `batch_01.csv`–`batch_05.csv`, enforces dataset integrity, taxonomy compliance, and exact set-algebra consistency across all 50 rows, computes strict/normalized and micro/macro metrics plus required/optional recall, and writes CSV and Markdown outputs.
- **Inputs**: `data/raw/skill_taxonomy.csv`, `data/raw/job_descriptions.csv`, `data/annotated/batches/batch_01.csv`–`05.csv`.
- **Outputs**:
  - On validation failure: `reports/validation_report.md` and exits with code `1` (halting metric calculation).
  - On validation pass: `data/annotated/merged_annotations.csv`, `results/per_job_metrics.csv`, `results/overall_metrics.csv`, `reports/evaluation_results.md`.
- **Important Module Constants**:
  - `EXPECTED_COLUMNS`: Exact 13-column list required for every batch.
  - `BATCH_FILES`: `["batch_01.csv", "batch_02.csv", "batch_03.csv", "batch_04.csv", "batch_05.csv"]`.

#### Functions in `src/evaluate_annotations.py`

1. **`split_skills(cell_value)`**: Splits semicolon-delimited strings into stripped non-empty lists (returns `[]` for empty strings).
2. **`compute_prf(tp, fp, fn)`**: Computes Precision, Recall, and F1 using `zero_division=0` (returns `0.0` whenever a denominator is `0`).
3. **`load_reference_data(skills_path, jobs_path)`**: Loads `approved_skills` set and `jobs_df` with `keep_default_na=False` so empty text never becomes `NaN`.
4. **`load_and_merge_batches(batches_dir)`**: Verifies all 5 batch CSVs exist, each has 10 rows, exact `EXPECTED_COLUMNS`, and exact `JD` IDs (`JD001`–`JD010`, etc.), then concatenates via `pd.concat(batch_dfs, ignore_index=True)`.
5. **`validate_merged_dataset(merged_df, jobs_df, approved_skills, initial_errors)`**:
   Checks:
   - Row count matches source (`50 == 50`), zero duplicate `jd_id`s, exact ID order, and **verbatim match** of `description` and `original_model_tags` against `job_descriptions.csv`.
   - Zero duplicate tags within any skill cell across all 8 skill columns.
   - Strict taxonomy membership (`items_set - approved_skills` must be empty) on `required_skills`, `optional_skills`, `correct_tags`, `missing_required_skills`, and `missing_optional_skills`.
   - Zero overlap between `required_skills` and `optional_skills` (`req & opt` empty).
   - Exact set identities:
     - `correct_tags == normalized_model_tags & ground_truth`
     - `wrong_tags == normalized_model_tags - ground_truth`
     - `missing_required_skills == required_skills - normalized_model_tags`
     - `missing_optional_skills == optional_skills - normalized_model_tags`
6. **`write_validation_report(errors, report_path)`**: Writes all validation errors to `reports/validation_report.md` if any check fails.
7. **`calculate_per_jd_metrics(merged_df)`**: Iterates over all 50 JDs; computes `strict_*` using `original_model_tags` vs. `ground_truth`, `normalized_*` using `normalized_model_tags` vs. `ground_truth`, and `required_skill_recall` / `optional_skill_recall` using `normalized_model_tags` (rounded to 6 decimal places).
8. **`calculate_overall_metrics(per_jd_df)`**: Sums TP/FP/FN across all 50 rows for Micro Precision/Recall/F1, takes `.mean()` of per-JD columns for Macro Precision/Recall/F1, and computes pooled Required and Optional Recall. Returns both the 6-row `pd.DataFrame` and a `summary` dictionary.
9. **`generate_evaluation_report(merged_df, summary, output_path)`**: Writes `reports/evaluation_results.md`.
10. **`main()`**: Connects all functions, halts on validation errors, otherwise saves the 4 output files and prints the overall metrics table.

#### Code Excerpt Explained (`calculate_per_jd_metrics`, lines 211–229)
```python
    for _, row in merged_df.iterrows():
        req = set(split_skills(row["required_skills"]))
        opt = set(split_skills(row["optional_skills"]))
        ground_truth = req | opt

        orig_tags = set(split_skills(row["original_model_tags"]))
        norm_tags = set(split_skills(row["normalized_model_tags"]))

        # Strict evaluation (exact matches before synonym normalization)
        strict_tp = len(orig_tags & ground_truth)
        strict_fp = len(orig_tags - ground_truth)
        strict_fn = len(ground_truth - orig_tags)
        strict_p, strict_r, strict_f1 = compute_prf(strict_tp, strict_fp, strict_fn)
```
Python set operators express evaluation logic directly:
- `|` is set **union** (`required | optional = ground_truth`).
- `&` is set **intersection** (`predicted & ground_truth = True Positives`).
- `-` is set **difference** (`predicted - ground_truth = False Positives`; `ground_truth - predicted = False Negatives`).

---

### Script 4: `src/analyze_failures.py` (280 lines)

- **Responsibility**: Reads validated outputs and prints a structured error-analysis summary covering the 3 failure patterns and synonym normalization counts.
- **Inputs**: `data/raw/skill_taxonomy.csv`, `data/annotated/merged_annotations.csv`, `results/per_job_metrics.csv`, `results/overall_metrics.csv`.
- **Outputs**: Prints formatted diagnostic report to stdout (does not modify files).
- **Execution Sequence**: `main()` → `load_evaluation_data()` → `analyze_out_of_taxonomy_errors()` → `analyze_unsupported_approved_errors()` → `analyze_missing_skills()` → `analyze_synonym_variations()` → `print_failure_summary()`.

#### Functions in `src/analyze_failures.py`

1. **`split_skills(cell_value)`**: Same semicolon-splitting helper.
2. **`load_evaluation_data(project_root)`**: Checks existence of all 4 input files and loads them (`keep_default_na=False` on `merged_annotations.csv` and `overall_metrics.csv` so blank optional cells stay `""`).
3. **`analyze_out_of_taxonomy_errors(merged_df, approved_skills)`**: **Pattern 1** — filters `wrong_tags` where `tag not in approved_skills`, counting frequency and affected JDs.
4. **`analyze_unsupported_approved_errors(merged_df, approved_skills)`**: **Pattern 2** — filters `wrong_tags` where `tag in approved_skills`, and cross-checks how many times each flagged skill was predicted *correctly* vs. *wrongly* across all 50 JDs (`skill_validity`).
5. **`analyze_missing_skills(merged_df)`**: **Pattern 3** — tallies `missing_required_skills` and `missing_optional_skills`, breaks down required misses by required-list length (`3`, `4`, or `5` skills), and breaks down optional misses by linguistic cue (`"Nice to have"`, `"Bonus if"`, `"is a plus"`).
6. **`analyze_synonym_variations(merged_df)`**: Zips `original_model_tags` and `normalized_model_tags` item-by-item and records every pair where `orig_tag != norm_tag` alongside its JD IDs.
7. **`print_failure_summary(overall_df, p1, p2, p3, syn)`**: Prints the formatted `ERROR ANALYSIS DIAGNOSTIC SUMMARY` to stdout.
8. **`main()`**: Runs all 4 analyzers and prints the summary inside `try/except`.

---

## 6. Python Source Code Explanation: Annotation Scripts

Inside `src/annotation/` live five batch scripts:
- `annotate_batch_01.py` (`JD001`–`JD010`, 266 lines)
- `annotate_batch_02.py` (`JD011`–`JD020`, 292 lines)
- `annotate_batch_03.py` (`JD021`–`JD030`, 288 lines)
- `annotate_batch_04.py` (`JD031`–`JD040`, 280 lines)
- `annotate_batch_05.py` (`JD041`–`JD050`, 287 lines)

> **Crucial Clarification**: These Python scripts did **not** automatically discover the ground-truth skills using NLP or rules. Each `BATCH_0X_ANNOTATIONS` dictionary contains **manually reviewed, evidence-grounded annotations** authored by reading each JD against `reports/evaluation_methodology.md`. The scripts apply those annotations reproducibly and run automated `assert` validation checks before writing CSVs.

### How `annotate_batch_01.py` Differs from `02.py`–`05.py`
- **`annotate_batch_01.py`** (`JD001`–`JD010`):
  - **Inputs**: `data/raw/skill_taxonomy.csv` + `data/annotated/annotation_template.csv`.
  - **Functions**:
    - `split_skills(cell_value)`
    - `load_inputs(skills_path, template_path)` → loads `approved_skills` and `template_df`.
    - `build_batch_01(template_df)` → filters `template_df` to `BATCH_01_IDS` and fills the 8 annotation columns from `BATCH_01_ANNOTATIONS` via `batch_df.at[idx, col] = val`.
    - `validate_batch(batch_df, approved_skills)` → asserts 10 rows, exact IDs, approved-taxonomy membership, non-empty `evidence_notes`, and exact set identities (`corr | wrong == norm`, `miss_req == req - norm`, `miss_opt == opt - norm`, etc.).
    - `main()` → resolves `project_root = Path(__file__).resolve().parent.parent.parent` (3 `.parent` calls because the script sits inside `src/annotation/`), builds, validates, and exports `data/annotated/batches/batch_01.csv`.

- **`annotate_batch_02.py` through `annotate_batch_05.py`** (`JD011`–`JD050`):
  - **Inputs**: `data/raw/skill_taxonomy.csv`, `data/raw/job_descriptions.csv`, and `data/annotated/batches/batch_01.csv` (used strictly to inherit the exact 13-column schema `column_order = batch1_df.columns.tolist()`).
  - **Functions** (parallel structure across Batches 2–5):
    - `split_skills(cell_value)`
    - `load_inputs(skills_path, jobs_path, batch1_path)` → returns `(approved_skills, jobs_df, column_order)`.
    - `build_batch_02` / `03` / `04` / `05(jobs_df, column_order)` → filters `jobs_df` to `BATCH_0X_IDS`, copies `model_tags` to `original_model_tags`, initializes empty annotation columns, populates `BATCH_0X_ANNOTATIONS`, and returns `batch_df[column_order]`.
    - `verify_batch_02` / `03` / `04` / `05(batch_df, jobs_df, approved_skills)` → runs all the same checks as Batch 1 **plus** asserts verbatim preservation against `jobs_df` (`description == expected_source["description"]` and `original_model_tags == expected_source["model_tags"]`).
    - `main()` → exports `data/annotated/batches/batch_02.csv` through `batch_05.csv`.

---

## 7. End-to-End Execution Flow

1. **Original datasets exist (`data/raw/`)**: `job_descriptions.csv` (50 JDs + model tags) and `skill_taxonomy.csv` (54 skills).
2. **Dataset inspection (`src/data_inspection.py`)**: Reads both raw CSVs, checks nulls/duplicates, catalogs all 61 unique predicted tags, identifies 8 candidate naming variants, 5 soft skills, and 6 unpredicted skills, and generates `reports/dataset_profile.md`.
3. **Methodology definition (`reports/evaluation_methodology.md`, manual)**: Defines TP/FP/FN rules, required vs. optional cues, the 8 context-verified synonym mappings, and evaluation formulas.
4. **Annotation template creation (`src/create_annotation_template.py`)**: Reads both raw CSVs and outputs the empty 50-row `data/annotated/annotation_template.csv`.
5. **Manual ground-truth review (human + AI-assisted review)**: Each of the 50 JDs is read individually against `skill_taxonomy.csv` and `evaluation_methodology.md` to determine `required_skills`, `optional_skills`, `normalized_model_tags`, `correct_tags`, `wrong_tags`, `missing_*`, and `evidence_notes`.
6. **Batch verification & export (`src/annotation/annotate_batch_01.py`–`05.py`)**: Applies the reviewed annotations in 5 batches of 10 rows, validates taxonomy and set identities, and writes `data/annotated/batches/batch_01.csv`–`batch_05.csv`.
7. **Batch merging & integrity validation (`src/evaluate_annotations.py`)**: Reads all 5 batch CSVs, validates row counts, column schema, verbatim source preservation, taxonomy rules, and set-consistency identities, and exports `data/annotated/merged_annotations.csv`.
8. **Strict evaluation (`src/evaluate_annotations.py`)**: Compares `original_model_tags` against `required_skills ∪ optional_skills` for each JD.
9. **Synonym-normalized evaluation (`src/evaluate_annotations.py`)**: Compares `normalized_model_tags` against `required_skills ∪ optional_skills` for each JD.
10. **Metric aggregation & reporting (`src/evaluate_annotations.py`)**: Computes micro, macro, required-skill recall, and optional-skill recall; writes `results/per_job_metrics.csv`, `results/overall_metrics.csv`, and `reports/evaluation_results.md`.
11. **Error analysis (`src/analyze_failures.py`)**: Reads the taxonomy, `merged_annotations.csv`, and result CSVs to print quantitative breakdowns for Pattern 1, Pattern 2, Pattern 3, and synonym impacts (documented in `reports/failure_analysis.md`).

```mermaid
flowchart TD
    A["data/raw/job_descriptions.csv (50 JDs)"] --> B["src/data_inspection.py"]
    C["data/raw/skill_taxonomy.csv (54 skills)"] --> B
    B --> D["reports/dataset_profile.md"]

    A --> E["src/create_annotation_template.py"]
    C --> E
    E --> F["data/annotated/annotation_template.csv"]

    F --> G["Manual Review vs. reports/evaluation_methodology.md"]
    G --> H["src/annotation/annotate_batch_01.py..05.py"]
    C --> H
    A --> H
    H --> I["data/annotated/batches/batch_01.csv..batch_05.csv"]

    I --> J["src/evaluate_annotations.py"]
    A --> J
    C --> J
    J -->|Validation Fails| K["reports/validation_report.md (Halt)"]
    J -->|Validation Passes| L["data/annotated/merged_annotations.csv"]
    J -->|Strict & Normalized Scoring| M["results/per_job_metrics.csv & results/overall_metrics.csv"]
    J --> N["reports/evaluation_results.md"]

    L --> O["src/analyze_failures.py"]
    M --> O
    C --> O
    O --> P["Stdout Error Summary -> documented in reports/failure_analysis.md"]
```

---

## 8. Evaluation Methodology

### A. True Positive (`TP`) — Correct Tag
A predicted tag that matches an approved skill in `skill_taxonomy.csv` (after controlled normalization in normalized mode) **and** is explicitly requested in that posting's text as either required or optional.
- **Dataset Example (`JD001`)**: Description states `"We need someone who knows Python, Statistics and Microsoft Excel."` Predicted `Statistics`, `Microsoft Excel`, and `Python` are all **TPs** (`correct_tags = Statistics; Microsoft Excel; Python`).

### B. False Positive (`FP`) — Wrong Tag
A predicted tag that is unsupported by the posting text, unrelated to the posting, or outside the 54-skill taxonomy.
- **Dataset Examples**:
  - *Out-of-taxonomy (`JD001`)*: Predicted `Teamwork`, which is neither mentioned in the text nor in `skill_taxonomy.csv`.
  - *Unsupported approved skill (`JD004`)*: Predicted `SAP`, which is in `skill_taxonomy.csv` but never appears in `JD004` (`Content Writing`, `Research`, `WordPress`, `SEO`).

### C. False Negative (`FN`) — Missing Skill
An approved skill explicitly requested in the job description (required or optional) that is absent from the model's predictions.
- **Dataset Example (`JD002`)**: Text states `"You will use React, TypeScript, CSS and JavaScript every day. Nice to have: HTML."` Model predicted `TypeScript; JavaScript; CSS`. Missing skills are `React` (`missing_required_skills`) and `HTML` (`missing_optional_skills`).

### D. Required vs. Optional Skills
- **Required skill cues**: `"Required: ..."`, `"We need someone who knows ..."`, `"You must be comfortable with ..."`, `"You will use ... every day."`
- **Optional skill cues**: `"Nice to have: ..."`, `"Bonus if you have used ..."`, `"... is a plus, not a must."`
- **Why separate them**: Missing a core daily requirement (`React`, `PostgreSQL`) hurts matching much more severely than missing a nice-to-have bonus (`HTML`, `Data Cleaning`). Separating them exposes that the model misses only `14.12%` of required skills vs. `60.00%` of optional skills.
- **How recall is calculated**:
  $$\text{Recall}_{\text{required}} = \frac{\text{Required Skills Matched}}{\text{Total Required Skills}}, \qquad \text{Recall}_{\text{optional}} = \frac{\text{Optional Skills Matched}}{\text{Total Optional Skills}}$$
  *(Note: Only recall is computed per category because False Positives cannot be partitioned into "required FP" vs. "optional FP" when a tag is absent from the JD text.)*

### E. Controlled Synonym Normalization
Eight surface-form variants appeared across 18 predictions (`9.0%` of 200 predictions):

| Original Tag | Canonical Skill | Occurrences | Context Rule |
|---|---|---:|---|
| `Excel` | `Microsoft Excel` | 5 | Shorthand; verify `Microsoft Excel` in JD (`JD020`, `JD030`, `JD031`, `JD047`, `JD050`). |
| `JS` | `JavaScript` | 1 | Abbreviation; verify `JavaScript` in JD (`JD022`). |
| `ML` | `Machine Learning` | 1 | Acronym; verify `Machine Learning` in JD (`JD048`). |
| `Financial Modeling` | `Financial Modelling` | 4 | US vs. UK spelling; verify `Financial Modelling` in JD (`JD007`, `JD017`, `JD027`, `JD047`). |
| `Node` | `Node.js` | 4 | Shorthand; **context-verified** against `Node.js` in JD (`JD003`, `JD013`, `JD023`, `JD043`). |
| `Postgres` | `PostgreSQL` | 1 | Shorthand; verify `PostgreSQL` in JD (`JD033`). |
| `API` | `REST APIs` | 1 | **Context-dependent**: mapped *only* when `REST APIs` is explicitly in JD (`JD023`). |
| `Social Media` | `Social Media Marketing` | 1 | **Context-dependent**: mapped *only* when marketing / `Social Media Marketing` is explicitly in JD (`JD045`). |

**Why context matters & why fuzzy matching was avoided**:
Blind fuzzy string matching could wrongly force-map generic mentions (e.g., mapping `API` to `REST APIs` in `JD013`, where the text only says `"build and test the APIs"` without specifying REST APIs, or mapping an unrelated phrase like `Java` ↔ `JavaScript`). Every mapping in `normalized_model_tags` was therefore manually verified against the posting text.

---

## 9. Evaluation Metrics Explained

### Formulas (with `zero_division = 0` convention)
For a single job description $i$ (or pooled dataset counts):
$$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}, \qquad \text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}, \qquad \text{F1} = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

- **Example (`JD003`, Normalized)**:
  - Ground truth (`6` skills): `Docker, REST APIs, PostgreSQL, Node.js, Git` (required) + `Python` (optional).
  - Normalized predictions (`5` tags): `REST APIs, PostgreSQL, Node.js, Leadership, Docker`.
  - `TP = 4`, `FP = 1` (`Leadership`), `FN = 2` (`Git`, `Python`).
  - $\text{Precision} = \frac{4}{4+1} = 0.8000\ (80.00\%)$
  - $\text{Recall} = \frac{4}{4+2} = 0.6667\ (66.67\%)$
  - $\text{F1} = \frac{2 \times 0.80 \times 0.6667}{0.80 + 0.6667} = 0.7273\ (72.73\%)$

### Micro vs. Macro Averaging
- **Micro Averaging**: Pools all `TP`, `FP`, and `FN` across all 50 JDs first, then computes Precision, Recall, and F1 once. Every individual skill prediction/ground-truth item has equal weight.
- **Macro Averaging**: Computes Precision, Recall, and F1 separately for each of the 50 JDs (`results/per_job_metrics.csv`), then takes the arithmetic mean across the 50 JDs. Every job posting has equal weight regardless of whether it lists 4 skills or 6 skills.

### Verified Project Results (Confirmed Against `results/overall_metrics.csv`)

| Mode | Averaging | `TP` | `FP` | `FN` | Precision | Recall | F1-Score |
|---|---|---:|---:|---:|---:|---:|---:|
| **Strict (Exact Match)** | Micro | 154 | 46 | 73 | 77.00% (`154/200`) | 67.84% (`154/227`) | **72.13%** |
| **Strict (Exact Match)** | Macro | 154 | 46 | 73 | 78.31% | 67.23% | **70.82%** |
| **Normalized (Synonym-Aware)** | Micro | 172 | 28 | 55 | 86.00% (`172/200`) | 75.77% (`172/227`) | **80.56%** |
| **Normalized (Synonym-Aware)** | Macro | 172 | 28 | 55 | 87.65% | 74.93% | **79.07%** |

- **Required Skill Recall (Normalized)**: `152 / 177 = 85.88%` (`25` missed)
- **Optional Skill Recall (Normalized)**: `20 / 50 = 40.00%` (`30` missed)

### Why Strict vs. Normalized Differ
Under strict matching, each of the 18 surface-form variants (`Node`, `Excel`, `Financial Modeling`, `JS`, `ML`, `Postgres`, `API`, `Social Media`) is penalized **twice**: once as a False Positive (unmatched prediction string) and once as a False Negative (canonical ground-truth skill not found). Normalizing those 18 predictions converts `18 FPs` and `18 FNs` into `18 TPs`, lifting Micro F1 by **+8.43 percentage points** (`72.13%` → `80.56%`).

### Why Micro vs. Macro Differ
In this dataset, JDs vary in ground-truth size (4 to 6 total skills) and prediction count (1 to 7 tags). Macro averaging weights a 4-skill JD with 1 tag (`JD010`, Normalized Precision `1.00`, Recall `0.25`, F1 `0.40`) equally with a 6-skill JD (`JD038`, F1 `1.00`), whereas Micro averaging weights each individual tag/skill instance equally. That explains why Macro Precision is slightly higher (`87.65%` vs. `86.00%`) while Macro F1 is slightly lower (`79.07%` vs. `80.56%`).

---

## 10. Failure Analysis

After controlled synonym normalization, **83 errors** remain: **28 False Positives** (Patterns 1 & 2) and **55 False Negatives** (Pattern 3).

### Pattern 1: Out-of-Taxonomy Behavioral Predictions (**16 FPs** across 16 JDs)
- **Breakdown**:
  - `Leadership`: **7** (`JD003`, `JD011`, `JD015`, `JD025`, `JD026`, `JD030`, `JD040`)
  - `Problem Solving`: **3** (`JD013`, `JD027`, `JD046`)
  - `Teamwork`: **3** (`JD001`, `JD019`, `JD039`)
  - `Communication`: **2** (`JD023`, `JD031`)
  - `Time Management`: **1** (`JD008`)
- **Real Examples**:
  - **`JD003` (Backend Developer Intern)**: Predicted `Leadership`, which is absent from the JD text and absent from `skill_taxonomy.csv`.
  - **`JD023` (Backend Developer Intern)**: Predicted `Communication`, coinciding with the closing boilerplate `"Good communication matters in this team."`, which is outside the technical taxonomy.
- **Impact on Candidate-Job Matching**: Adds unindexed soft-skill tags that cannot match canonical taxonomy filters and dilute precision.

### Pattern 2: Unsupported Approved-Skill Predictions (**12 FPs** across 12 JDs)
- **Breakdown**:
  - `SAP`: **4 wrong** (`JD004`, `JD040`, `JD044`, `JD047`), **0 correct**
  - `Kubernetes`: **3 wrong** (`JD007`, `JD012`, `JD025`), **0 correct**
  - `Blockchain`: **3 wrong** (`JD018`, `JD030`, `JD035`), **0 correct**
  - `Machine Learning`: **2 wrong** (`JD005`, `JD041`), **3 correct** (`JD018`, `JD038`, `JD048`)
- **Why taxonomy membership alone is not enough**: `Machine Learning` is in `skill_taxonomy.csv` and is *valid* in `JD018` (`"Required: Machine Learning, Pandas, SQL and PyTorch"`), but *wrong* in `JD005` (a Marketing posting requiring `Canva, Email Marketing, Copywriting and Google Analytics` with zero mention of ML). Similarly, `JD007` (Finance Intern at `Lumen Cloud Systems`) had `Kubernetes` predicted despite zero mention in the text.
- **Observed Facts vs. Hypothesis**:
  - *Observed fact*: Every wrong `SAP` occurred on `Orbit Logistics`, every wrong `Kubernetes` on `Lumen Cloud Systems`, every wrong `Blockchain` on `Kosha Fintech`, and every wrong `Machine Learning` on `Nimbus AI Labs`.
  - *Hypothesis (unverified)*: The model may be associating company names/industries with domain skills rather than grounding tags strictly in requirement clauses. Because model internals/training data are unavailable in this repository, this remains a hypothesis rather than a proven causal mechanism.
- **Impact on Candidate-Job Matching**: Misleads candidates with false prerequisites (e.g., `Kubernetes` on a Finance posting), causing qualified applicants to skip relevant roles.

### Pattern 3: Missing Skill Extraction (**55 FNs** across 38 JDs)
- **Missing Required Skills**: **25** out of `177` (`14.12%` miss rate, across 20 JDs):
  - 3-skill required lists (`29` JDs): `16 / 87` missed (`18.4%`)
  - 4-skill required lists (`15` JDs): `6 / 60` missed (`10.0%`)
  - 5-skill required lists (`6` JDs): `3 / 30` missed (`10.0%`)
  - *Example (`JD010`, HR Intern)*: Missed `Interviewing` and `HR Operations` from `"You will use Recruiting, Interviewing and HR Operations every day."`
- **Missing Optional Skills**: **30** out of `50` (`60.00%` miss rate, across 30 JDs):
  - `"is a plus"` phrasing: `11 / 15` missed (`73.3%`)
  - `"Bonus if"` phrasing: `11 / 20` missed (`55.0%`)
  - `"Nice to have"` phrasing: `8 / 15` missed (`53.3%`)
  - *Example (`JD001`, Data Analyst Intern)*: Missed `Data Cleaning` from `"Data Cleaning is a plus, not a must."`
- **Why missing optional skills matter**: Although optional skills are non-mandatory, missing `60%` of them removes key ranking differentiators (e.g., `Python` in `JD003`, `SQL` in `JD031`/`JD041`, `CSS` in `JD032`/`JD042`) that distinguish top candidates when multiple applicants meet all required skills.

---

## 11. Proposed Improvement

> **Status**: **Proposed design only — NOT yet implemented or tested in code.**

**Evidence-Grounded, Taxonomy-Constrained Skill Extraction** proposes replacing unconstrained tag generation with five integrated safeguards:
1. **Taxonomy-Constrained Selection**: Restrict output candidates strictly to the 54 canonical names in `data/raw/skill_taxonomy.csv` (blocking Pattern 1 behavioral tags).
2. **Mandatory Evidence Span Extraction**: Require a verbatim supporting substring from the job description body for every extracted skill, excluding company names, job titles, and generic culture boilerplate (blocking Pattern 2 hallucinations).
3. **Separate Required vs. Optional Slot Extraction**: Extract mandatory requirement clauses and optional/bonus clauses in separate slots to reduce Pattern 3 omissions—especially trailing optional clauses.
4. **Controlled Synonym Normalization**: Map validated shorthand variants (`Excel`, `JS`, `ML`, `Financial Modeling`, `Node`, `Postgres`, `API`, `Social Media`) only when supported by the extracted evidence span.
5. **Deterministic Post-Check Rejection**: Programmatically reject any predicted tag whose cited evidence substring does not actually appear in the description text or whose skill name is not in `skill_taxonomy.csv`.

### Proposed Validation Plan (40-Development / 10-Holdout Split)
- **Split**: `40` development JDs (`4` per role) for prompt/rule refinement and `10` strictly unseen holdout JDs (`1` per each of the 10 roles).
- **Controlled Comparison**: Run both the baseline predictions and the proposed extractor on the same 10 holdout JDs, scoring both against `data/annotated/merged_annotations.csv` and `reports/evaluation_methodology.md`, comparing Strict/Normalized P/R/F1, Required/Optional Recall, and unsupported FPs, plus manually auditing every extracted evidence span.

---

## 12. How to Run the Project

Run all commands in **Windows PowerShell** from the project root directory.

### 1. Open Project Directory
```powershell
cd D:\PROJECTS\job-description-skill-evaluator
```

### 2. Create a Virtual Environment (if needed)
```powershell
python -m venv venv
```

### 3. Activate the Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```
Expected output: Installs `pandas>=2.0.0` (and its dependencies such as `numpy`).

### 5. Run Dataset Inspection
```powershell
python src/data_inspection.py
```
- **Expected output**: Logs loading of 54 skills and 50 JDs, prints Parts A, B, and C to the console, and writes `reports/dataset_profile.md`.
- **Overwrite warning**: **Overwrites** `reports/dataset_profile.md`.

### 6. Create Annotation Template *(Optional — only if regenerating blank template)*
```powershell
python src/create_annotation_template.py
```
- **Expected output**: Prints `Loaded 54 unique approved skills from skill_taxonomy.csv.`, `Created annotation template with 50 rows and 13 columns.`, and the output path.
- **Overwrite warning**: **Overwrites** `data/annotated/annotation_template.csv`.
- **Important warning about annotation scripts**: **Do not re-run `src/annotation/annotate_batch_01.py` through `05.py` unless you intend to overwrite `data/annotated/batches/batch_01.csv`–`batch_05.csv`.** Existing reviewed batch CSVs should be preserved directly.

### 7. Run Evaluation Script
```powershell
python src/evaluate_annotations.py
```
- **Expected output**: Prints `Validation passed for all 50 job descriptions (JD001-JD050).`, lists saved paths, and prints the 6-row Overall Evaluation Summary table.
- **Overwrite warning**: **Overwrites** `data/annotated/merged_annotations.csv`, `results/per_job_metrics.csv`, `results/overall_metrics.csv`, and `reports/evaluation_results.md` (or writes `reports/validation_report.md` if validation fails).

### 8. Run Failure Analysis Script
```powershell
python src/analyze_failures.py
```
- **Expected output**: Prints `ERROR ANALYSIS DIAGNOSTIC SUMMARY` with overall metrics, Pattern 1 (`16` FPs), Pattern 2 (`12` FPs), Pattern 3 (`55` FNs with list-length and optional-cue breakdowns), and the `18` recovered synonym instances.
- **Overwrite warning**: **None** — this script is read-only and prints solely to stdout.

---

## 13. Interview Preparation & Verified Limitations

### Elevator Pitches

#### 30-Second Explanation
> "I built the **Job Description Skill Evaluator**, a Python and Pandas evaluation pipeline that audits an AI skill-tagging model across 50 job descriptions against a 54-skill taxonomy. I created evidence-grounded ground-truth annotations separating required and optional skills, added validation checks and controlled synonym normalization, and evaluated Strict vs. Normalized Precision, Recall, and F1—improving Micro F1 from 72.13% to 80.56% by isolating naming variants and identifying 83 remaining errors across three patterns."

#### 1-Minute Explanation
> "In recruitment matching, automated skill taggers frequently hurt search quality when they hallucinate skills, emit unapproved soft skills, or miss requirements. For **Job Description Skill Evaluator**, I did not train the tagger itself—instead, I built a reproducible evaluation system in Python and Pandas to audit its predictions on 50 job postings against a 54-skill canonical taxonomy.
>
> First, I profiled the raw data and designed a strict evaluation methodology separating required skills from optional ones and defining 8 context-verified synonym mappings without fuzzy matching. Then I validated 50 evidence-backed annotations in 5 batches, merged them with automated set-consistency checks, and computed both Strict and Normalized Precision, Recall, and F1. Normalization lifted Micro F1 from 72.13% to 80.56%, while category recall revealed 85.88% recall on required skills versus only 40.00% on optional skills. Finally, my failure analysis diagnosed 16 out-of-taxonomy behavioral tags, 12 unsupported hallucinations, and 55 missed skills, leading to a proposed evidence-grounded, taxonomy-constrained architecture."

#### 2-Minute Explanation
> "The **Job Description Skill Evaluator** is a Python-based auditing and evaluation pipeline for automated job skill extraction. It takes two raw inputs: 50 job descriptions (`JD001`–`JD050`) that already contain predictions from an existing AI model, and a 54-skill approved taxonomy.
>
> **Stage 1 — Data Inspection & Methodology**: Using `src/data_inspection.py`, I verified zero nulls and duplicates across all 50 postings and 200 predicted tag instances, finding 61 unique predicted tags where 13 did not match the 54-skill taxonomy. I then documented an evaluation policy in `reports/evaluation_methodology.md` with three core rules: every ground-truth label must be explicitly quoted in the JD text, required skills must be tracked separately from optional skills, and 8 shorthand/spelling variants (like `JS` → `JavaScript` and `API` → `REST APIs`) are normalized only after verifying posting context—never via blind fuzzy matching.
>
> **Stage 2 — Ground-Truth Annotation & Validation**: Using `src/create_annotation_template.py` and five batch scripts (`src/annotation/annotate_batch_01.py`–`05.py`), I encoded manually reviewed annotations and evidence notes in 10-row batches. `src/evaluate_annotations.py` merges the 5 batches and enforces strict integrity checks: verbatim source preservation, taxonomy membership, non-overlapping required/optional sets, and exact set-algebra identities before computing any metric.
>
> **Stage 3 — Results & Error Diagnosis**: Strict evaluation gave 72.13% Micro F1 (`77.00%` P, `67.84%` R), while controlled normalization recovered 18 surface-form matches and raised Micro F1 to 80.56% (`86.00%` P, `75.77%` R; Macro F1 `79.07%`). Breaking recall down by priority exposed a major gap: 85.88% recall on required skills vs. 40.00% on optional skills. Using `src/analyze_failures.py`, I grouped the remaining 83 errors into 16 out-of-taxonomy soft skills, 12 unsupported approved-skill hallucinations, and 55 missed skills—and proposed an unimplemented evidence-grounded, taxonomy-constrained redesign with a 40-dev / 10-holdout test plan."

---

### 10 Technical Interview Questions & Answers

1. **Did you train the skill-extraction model yourself?**
   No. The predictions already exist in `model_tags` inside `data/raw/job_descriptions.csv`. This project is the evaluation, validation, and error-diagnosis pipeline built to audit those predictions.
2. **Why separate Strict and Normalized evaluation instead of only reporting one score?**
   Strict matching double-penalizes harmless naming differences like `Excel` vs. `Microsoft Excel` as both an `FP` and an `FN`. Reporting both quantifies the exact formatting penalty (`+8.43` percentage points Micro F1) while keeping raw predictions traceable.
3. **Why did you avoid automated fuzzy matching for synonym normalization?**
   Fuzzy matching can introduce false equivalences (`Java` vs. `JavaScript`) or map ambiguous abbreviations (`API` → `REST APIs`) when the text only says generic `"APIs"`, as seen in `JD013`.
4. **How do you guarantee the merged ground truth has no labeling contradictions?**
   `validate_merged_dataset()` in `src/evaluate_annotations.py` halts execution and writes `reports/validation_report.md` unless `correct_tags == norm & gt`, `wrong_tags == norm - gt`, `missing_required == req - norm`, `missing_optional == opt - norm`, `req & opt == ∅`, and all source descriptions/tags match verbatim.
5. **Why can't you compute Precision or F1 separately for Required vs. Optional skills?**
   A False Positive (e.g., `Leadership` or unsupported `SAP`) is not in the JD text at all, so it cannot be assigned to "required" or "optional." Only Recall (`TP / (TP + FN)`) is well-defined per priority category.
6. **What happens if a JD has zero predicted tags or zero ground-truth skills?**
   `compute_prf()` checks denominators before dividing (`if (tp + fp) > 0 else 0.0`), implementing the `zero_division=0` convention cleanly.
7. **Why are `data/raw/` and `data/annotated/` separated?**
   `data/raw/` is read-only source input; `data/annotated/` stores derived templates, batch reviews, and merged ground truth. This prevents accidental overwrites of raw data.
8. **Why did Pattern 2 (`SAP`, `Kubernetes`, `Blockchain`, `Machine Learning`) pass a simple taxonomy check?**
   Because all four skills are valid entries in `skill_taxonomy.csv`. Filtering against the taxonomy alone catches Pattern 1 (`16` soft skills), not Pattern 2 (`12` unsupported technical skills)—which requires text-evidence grounding.
9. **What is your hypothesis for why Pattern 2 hallucinations happened?**
   Every wrong `SAP` appeared on `Orbit Logistics`, every wrong `Kubernetes` on `Lumen Cloud Systems`, every wrong `Blockchain` on `Kosha Fintech`, and every wrong `Machine Learning` on `Nimbus AI Labs`. One hypothesis is company-name domain association, though this cannot be confirmed without inspecting the external model.
10. **Have you implemented the Evidence-Grounded, Taxonomy-Constrained extractor?**
    No. It is documented as a proposed architecture with a 40-development / 10-holdout validation plan in `reports/failure_analysis.md`, not yet implemented.

---

### 5 Python & Pandas Questions Related to This Implementation

1. **Why do `evaluate_annotations.py`, `analyze_failures.py`, and the batch scripts pass `keep_default_na=False` to `pd.read_csv()`?**
   By default, Pandas turns empty CSV cells into `NaN` (`float`). Passing `keep_default_na=False` keeps empty skill fields like `wrong_tags` or `missing_required_skills` as empty strings `""`, preventing type errors in `split_skills()`.
2. **How does `split_skills()` handle empty cells and extra spaces?**
   `if not cell_value or not isinstance(cell_value, str): return []`, otherwise `[item.strip() for item in cell_value.split(";") if item.strip()]`. That handles empty fields and trailing semicolons cleanly.
3. **Why did you convert skill lists into Python `set`s inside `calculate_per_jd_metrics()`?**
   Sets make `TP` (`orig_tags & ground_truth`), `FP` (`orig_tags - ground_truth`), and `FN` (`ground_truth - orig_tags`) single-line operations and automatically ignore tag ordering and duplicate formatting issues.
4. **Why do `src/data_inspection.py` and `src/evaluate_annotations.py` use `.parent.parent`, while `src/annotation/annotate_batch_01.py` uses `.parent.parent.parent`?**
   `Path(__file__).resolve()` gives the script's absolute path. Scripts in `src/` are 1 folder below root (`parent.parent`), while batch scripts in `src/annotation/` are 2 folders below root (`parent.parent.parent`).
5. **How does `annotate_batch_02.py` ensure column order matches `batch_01.csv`?**
   `load_inputs()` reads `batch_01.csv` and extracts `column_order = batch1_df.columns.tolist()`, then `build_batch_02()` returns `batch_df[column_order]`.

---

### 5 AI Evaluation Questions Related to This Project

1. **Why evaluate at both Micro and Macro levels?**
   Micro averaging measures overall tag-level accuracy across all 200 predictions and 227 ground-truth skills; Macro averaging treats all 50 JDs equally so strong performance on long postings cannot hide weak performance on short ones (like `JD010` with Recall `0.25`).
2. **Which error type is worse in candidate-job matching: Pattern 2 (`FP`) or Pattern 3 (`FN`)?**
   Both hurt differently: Pattern 2 (`Kubernetes` on a Finance role) scares qualified candidates away and lowers precision; Pattern 3 (missing `React` in `JD002` or `REST APIs` in `JD043`) prevents postings from appearing in skill-based search filters, hurting recall.
3. **Why did optional skills have only `40.00%` recall while required skills had `85.88%`?**
   In this dataset, optional skills appear in trailing secondary clauses (`"is a plus, not a must"` missed `73.3%`, `"Bonus if"` `55.0%`, `"Nice to have"` `53.3%`), which the baseline model frequently dropped.
4. **In `JD029` and `JD038`, why were `Customer Support` and `Machine Learning` marked `optional_skills` even though the job titles were `Customer Support Intern` and `Machine Learning Intern`?**
   Because `reports/evaluation_methodology.md` enforces **no title-based inference**: `JD029` states `"Nice to have: Customer Support"` and `JD038` states `"Bonus if you have used Machine Learning"`, so ground truth follows the explicit requirement text.
5. **Why hold out 10 role-stratified JDs (`1` per role) when testing the proposed improvement?**
   If prompt rules or synonym maps are tuned on all 50 JDs, you overfit to the known examples. Keeping 10 role-balanced postings unseen provides an unbiased comparison against the baseline.

---

### Common Mistakes to Avoid When Explaining This Project
- **Do not claim you trained or fine-tuned the tagging model**: `model_tags` came pre-generated in the raw dataset; your code is the evaluation and auditing pipeline.
- **Do not claim the proposed improvement is implemented**: Evidence-grounded, taxonomy-constrained extraction is a documented proposal only.
- **Do not say Python extracted the ground truth automatically**: The `BATCH_0X_ANNOTATIONS` dictionaries were manually reviewed against JD text and then validated by Python.
- **Do not say fuzzy matching was used during metric evaluation**: `data_inspection.py` uses `difflib` only for preliminary exploratory discovery; actual evaluation uses context-verified normalization (`normalized_model_tags`).
- **Do not overstate hypotheses as proven facts**: Company-domain hallucination in Pattern 2 is an observed pattern and plausible hypothesis, not proven without access to the tagging model's internals.

---

### Verified Limitations Discovered in Code Inspection
1. **External model internals unobserved**: Only `model_tags` outputs exist in `data/raw/job_descriptions.csv`; model prompts, weights, and confidence scores are unavailable.
2. **Dataset-specific exploratory heuristics**: `abbreviation_map` in `src/data_inspection.py` and `by_optional_cue` (`"Nice to have"`, `"Bonus if"`, `"is a plus"`) in `src/analyze_failures.py` are tailored to the 50-JD synthetic corpus.
3. **Hardcoded batch validation assumptions**: `src/evaluate_annotations.py` expects exactly 5 batch files of 10 rows each (`JD001`–`JD050`).
4. **Positional synonym zipping**: `analyze_synonym_variations()` in `src/analyze_failures.py` uses `zip(orig, norm)`, which relies on `normalized_model_tags` preserving the exact item count and order of `original_model_tags`.
5. **Failure report not auto-generated**: `src/data_inspection.py` generates `reports/dataset_profile.md` and `src/evaluate_annotations.py` generates `reports/evaluation_results.md`, whereas `src/analyze_failures.py` prints diagnostics to stdout and does not overwrite `reports/failure_analysis.md`.
