"""Merge annotated batches, validate dataset integrity, and compute evaluation metrics.

Metric Evaluation: Merge Annotations and Calculate Evaluation Metrics.
Reads the 5 reviewed annotation batches (JD001-JD050), validates taxonomy and
set consistency rules against reports/evaluation_methodology.md, computes strict and
normalized Precision/Recall/F1 (micro, macro, and per-JD) plus required vs.
optional skill recall, and exports:
  - data/annotated/merged_annotations.csv
  - results/per_job_metrics.csv
  - results/overall_metrics.csv
  - reports/evaluation_results.md
"""

from pathlib import Path
import sys
import pandas as pd


EXPECTED_COLUMNS = [
    "jd_id",
    "title",
    "company",
    "description",
    "required_skills",
    "optional_skills",
    "original_model_tags",
    "normalized_model_tags",
    "correct_tags",
    "wrong_tags",
    "missing_required_skills",
    "missing_optional_skills",
    "evidence_notes",
]

BATCH_FILES = [f"batch_{i:02d}.csv" for i in range(1, 6)]


def split_skills(cell_value: str) -> list[str]:
    """Split a semicolon-delimited skill string into a list of stripped strings."""
    if not cell_value or not isinstance(cell_value, str):
        return []
    return [item.strip() for item in cell_value.split(";") if item.strip()]


def compute_prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    """Compute Precision, Recall, and F1 with zero_division=0 convention."""
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    return precision, recall, f1


def load_reference_data(skills_path: Path, jobs_path: Path) -> tuple[set[str], pd.DataFrame]:
    """Load the approved skill taxonomy and original job descriptions."""
    if not skills_path.exists():
        raise FileNotFoundError(f"Approved skill list not found: {skills_path}")
    if not jobs_path.exists():
        raise FileNotFoundError(f"Original job descriptions not found: {jobs_path}")

    skills_df = pd.read_csv(skills_path)
    jobs_df = pd.read_csv(jobs_path, keep_default_na=False)
    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())
    return approved_skills, jobs_df


def load_and_merge_batches(batches_dir: Path) -> tuple[pd.DataFrame, list[str]]:
    """Load all 5 batch CSV files, verify batch structure, and concatenate them."""
    batch_dfs = []
    errors = []

    for batch_idx, filename in enumerate(BATCH_FILES, start=1):
        batch_path = batches_dir / filename
        if not batch_path.exists():
            errors.append(f"Missing batch file: {batch_path}")
            continue

        df = pd.read_csv(batch_path, keep_default_na=False)
        if len(df) != 10:
            errors.append(f"{filename} has {len(df)} rows (expected 10).")

        if df.columns.tolist() != EXPECTED_COLUMNS:
            errors.append(
                f"{filename} columns {df.columns.tolist()} do not match expected schema {EXPECTED_COLUMNS}."
            )

        expected_batch_ids = [f"JD{j:03d}" for j in range((batch_idx - 1) * 10 + 1, batch_idx * 10 + 1)]
        if "jd_id" in df.columns and df["jd_id"].tolist() != expected_batch_ids:
            errors.append(f"{filename} job IDs do not match expected order {expected_batch_ids}.")

        batch_dfs.append(df)

    merged_df = pd.concat(batch_dfs, ignore_index=True) if batch_dfs else pd.DataFrame()
    return merged_df, errors


def validate_merged_dataset(
    merged_df: pd.DataFrame,
    jobs_df: pd.DataFrame,
    approved_skills: set[str],
    initial_errors: list[str],
) -> list[str]:
    """Run dataset integrity, taxonomy, and set-consistency validations."""
    errors = list(initial_errors)
    if merged_df.empty:
        errors.append("Merged dataset is empty.")
        return errors

    # A. Dataset-level checks
    if len(merged_df) != len(jobs_df):
        errors.append(f"Merged row count ({len(merged_df)}) != source row count ({len(jobs_df)}).")

    expected_ids = jobs_df["jd_id"].tolist()
    if merged_df["jd_id"].duplicated().any():
        dup_ids = merged_df.loc[merged_df["jd_id"].duplicated(), "jd_id"].tolist()
        errors.append(f"Duplicate job IDs found in merged dataset: {dup_ids}")

    if merged_df["jd_id"].tolist() != expected_ids:
        errors.append("Merged jd_id order or set does not match source data/raw/job_descriptions.csv.")

    # Verify original descriptions and original model tags
    if len(merged_df) == len(jobs_df):
        desc_mismatch = merged_df.loc[merged_df["description"] != jobs_df["description"], "jd_id"].tolist()
        if desc_mismatch:
            errors.append(f"Description mismatch against source CSV in JDs: {desc_mismatch}")

        tag_mismatch = merged_df.loc[merged_df["original_model_tags"] != jobs_df["model_tags"], "jd_id"].tolist()
        if tag_mismatch:
            errors.append(f"original_model_tags mismatch against source model_tags in JDs: {tag_mismatch}")

    # B & C. Per-JD taxonomy and set-consistency checks
    taxonomy_checked_cols = [
        "required_skills",
        "optional_skills",
        "correct_tags",
        "missing_required_skills",
        "missing_optional_skills",
    ]
    all_skill_cols = taxonomy_checked_cols + [
        "original_model_tags",
        "normalized_model_tags",
        "wrong_tags",
    ]

    for _, row in merged_df.iterrows():
        jid = row["jd_id"]

        # Duplicate check inside individual fields
        for col in all_skill_cols:
            items = split_skills(row[col])
            if len(items) != len(set(items)):
                errors.append(f"{jid} column '{col}' contains duplicate skills: {items}")

        # Approved taxonomy check (strictly on ground-truth, correct, and missing fields)
        for col in taxonomy_checked_cols:
            items_set = set(split_skills(row[col]))
            unapproved = items_set - approved_skills
            if unapproved:
                errors.append(f"{jid} column '{col}' contains unapproved skills: {sorted(unapproved)}")

        req = set(split_skills(row["required_skills"]))
        opt = set(split_skills(row["optional_skills"]))
        norm = set(split_skills(row["normalized_model_tags"]))
        corr = set(split_skills(row["correct_tags"]))
        wrong = set(split_skills(row["wrong_tags"]))
        miss_req = set(split_skills(row["missing_required_skills"]))
        miss_opt = set(split_skills(row["missing_optional_skills"]))

        if req & opt:
            errors.append(f"{jid}: overlap between required_skills and optional_skills: {sorted(req & opt)}")

        ground_truth = req | opt

        if corr != (norm & ground_truth):
            errors.append(
                f"{jid}: correct_tags {sorted(corr)} != normalized_model_tags & ground_truth {sorted(norm & ground_truth)}"
            )
        if wrong != (norm - ground_truth):
            errors.append(
                f"{jid}: wrong_tags {sorted(wrong)} != normalized_model_tags - ground_truth {sorted(norm - ground_truth)}"
            )
        if miss_req != (req - norm):
            errors.append(
                f"{jid}: missing_required_skills {sorted(miss_req)} != required_skills - normalized_model_tags {sorted(req - norm)}"
            )
        if miss_opt != (opt - norm):
            errors.append(
                f"{jid}: missing_optional_skills {sorted(miss_opt)} != optional_skills - normalized_model_tags {sorted(opt - norm)}"
            )

    return errors


def write_validation_report(errors: list[str], report_path: Path) -> None:
    """Write validation failures to reports/validation_report.md."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Validation Report: Failed Integrity Checks",
        "",
        "Metric calculation was halted because one or more validation rules failed:",
        "",
    ]
    for err in errors:
        lines.append(f"- {err}")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def calculate_per_jd_metrics(merged_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate strict, normalized, and category-level metrics for each JD."""
    records = []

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

        # Normalized evaluation (set-based comparison after controlled normalization)
        norm_tp = len(norm_tags & ground_truth)
        norm_fp = len(norm_tags - ground_truth)
        norm_fn = len(ground_truth - norm_tags)
        norm_p, norm_r, norm_f1 = compute_prf(norm_tp, norm_fp, norm_fn)

        # Required vs. optional recall (using normalized predictions)
        req_count = len(req)
        req_matches = len(req & norm_tags)
        req_recall = req_matches / req_count if req_count > 0 else 0.0

        opt_count = len(opt)
        opt_matches = len(opt & norm_tags)
        opt_recall = opt_matches / opt_count if opt_count > 0 else 0.0

        records.append({
            "jd_id": row["jd_id"],
            "title": row["title"],
            "strict_tp": strict_tp,
            "strict_fp": strict_fp,
            "strict_fn": strict_fn,
            "strict_precision": round(strict_p, 6),
            "strict_recall": round(strict_r, 6),
            "strict_f1": round(strict_f1, 6),
            "normalized_tp": norm_tp,
            "normalized_fp": norm_fp,
            "normalized_fn": norm_fn,
            "normalized_precision": round(norm_p, 6),
            "normalized_recall": round(norm_r, 6),
            "normalized_f1": round(norm_f1, 6),
            "required_skill_count": req_count,
            "required_skill_matches": req_matches,
            "required_skill_recall": round(req_recall, 6),
            "optional_skill_count": opt_count,
            "optional_skill_matches": opt_matches,
            "optional_skill_recall": round(opt_recall, 6),
        })

    return pd.DataFrame(records)


def calculate_overall_metrics(per_jd_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Compute overall micro, macro, and category recall summaries."""
    strict_tp = int(per_jd_df["strict_tp"].sum())
    strict_fp = int(per_jd_df["strict_fp"].sum())
    strict_fn = int(per_jd_df["strict_fn"].sum())
    s_micro_p, s_micro_r, s_micro_f1 = compute_prf(strict_tp, strict_fp, strict_fn)

    s_macro_p = float(per_jd_df["strict_precision"].mean())
    s_macro_r = float(per_jd_df["strict_recall"].mean())
    s_macro_f1 = float(per_jd_df["strict_f1"].mean())

    norm_tp = int(per_jd_df["normalized_tp"].sum())
    norm_fp = int(per_jd_df["normalized_fp"].sum())
    norm_fn = int(per_jd_df["normalized_fn"].sum())
    n_micro_p, n_micro_r, n_micro_f1 = compute_prf(norm_tp, norm_fp, norm_fn)

    n_macro_p = float(per_jd_df["normalized_precision"].mean())
    n_macro_r = float(per_jd_df["normalized_recall"].mean())
    n_macro_f1 = float(per_jd_df["normalized_f1"].mean())

    req_total = int(per_jd_df["required_skill_count"].sum())
    req_matched = int(per_jd_df["required_skill_matches"].sum())
    req_recall = req_matched / req_total if req_total > 0 else 0.0

    opt_total = int(per_jd_df["optional_skill_count"].sum())
    opt_matched = int(per_jd_df["optional_skill_matches"].sum())
    opt_recall = opt_matched / opt_total if opt_total > 0 else 0.0

    rows = [
        {
            "evaluation_mode": "Strict (Exact Match)",
            "averaging": "Micro",
            "total_tp": strict_tp,
            "total_fp": strict_fp,
            "total_fn": strict_fn,
            "precision": round(s_micro_p, 6),
            "recall": round(s_micro_r, 6),
            "f1_score": round(s_micro_f1, 6),
            "numerator": strict_tp,
            "denominator": strict_tp + strict_fn,
            "notes": "Pooled counts across all 50 JDs using original_model_tags.",
        },
        {
            "evaluation_mode": "Strict (Exact Match)",
            "averaging": "Macro",
            "total_tp": strict_tp,
            "total_fp": strict_fp,
            "total_fn": strict_fn,
            "precision": round(s_macro_p, 6),
            "recall": round(s_macro_r, 6),
            "f1_score": round(s_macro_f1, 6),
            "numerator": len(per_jd_df),
            "denominator": len(per_jd_df),
            "notes": "Arithmetic mean across 50 JDs (zero_division=0).",
        },
        {
            "evaluation_mode": "Normalized (Synonym-Aware)",
            "averaging": "Micro",
            "total_tp": norm_tp,
            "total_fp": norm_fp,
            "total_fn": norm_fn,
            "precision": round(n_micro_p, 6),
            "recall": round(n_micro_r, 6),
            "f1_score": round(n_micro_f1, 6),
            "numerator": norm_tp,
            "denominator": norm_tp + norm_fn,
            "notes": "Pooled counts across all 50 JDs using normalized_model_tags.",
        },
        {
            "evaluation_mode": "Normalized (Synonym-Aware)",
            "averaging": "Macro",
            "total_tp": norm_tp,
            "total_fp": norm_fp,
            "total_fn": norm_fn,
            "precision": round(n_macro_p, 6),
            "recall": round(n_macro_r, 6),
            "f1_score": round(n_macro_f1, 6),
            "numerator": len(per_jd_df),
            "denominator": len(per_jd_df),
            "notes": "Arithmetic mean across 50 JDs (zero_division=0).",
        },
        {
            "evaluation_mode": "Category Recall (Normalized)",
            "averaging": "Required Skills",
            "total_tp": req_matched,
            "total_fp": "",
            "total_fn": req_total - req_matched,
            "precision": "",
            "recall": round(req_recall, 6),
            "f1_score": "",
            "numerator": req_matched,
            "denominator": req_total,
            "notes": f"Correctly predicted required skills / Total required skills ({req_matched}/{req_total}).",
        },
        {
            "evaluation_mode": "Category Recall (Normalized)",
            "averaging": "Optional Skills",
            "total_tp": opt_matched,
            "total_fp": "",
            "total_fn": opt_total - opt_matched,
            "precision": "",
            "recall": round(opt_recall, 6),
            "f1_score": "",
            "numerator": opt_matched,
            "denominator": opt_total,
            "notes": f"Correctly predicted optional skills / Total optional skills ({opt_matched}/{opt_total}).",
        },
    ]

    summary = {
        "jd_count": len(per_jd_df),
        "strict_tp": strict_tp,
        "strict_fp": strict_fp,
        "strict_fn": strict_fn,
        "strict_micro": (s_micro_p, s_micro_r, s_micro_f1),
        "strict_macro": (s_macro_p, s_macro_r, s_macro_f1),
        "norm_tp": norm_tp,
        "norm_fp": norm_fp,
        "norm_fn": norm_fn,
        "norm_micro": (n_micro_p, n_micro_r, n_micro_f1),
        "norm_macro": (n_macro_p, n_macro_r, n_macro_f1),
        "req_matched": req_matched,
        "req_total": req_total,
        "req_recall": req_recall,
        "opt_matched": opt_matched,
        "opt_total": opt_total,
        "opt_recall": opt_recall,
    }

    return pd.DataFrame(rows), summary


def generate_evaluation_report(
    merged_df: pd.DataFrame, summary: dict, output_path: Path
) -> None:
    """Write a comprehensive evaluation summary to reports/evaluation_results.md."""
    total_predicted_orig = sum(len(split_skills(val)) for val in merged_df["original_model_tags"])
    total_predicted_norm = sum(len(split_skills(val)) for val in merged_df["normalized_model_tags"])
    total_required = summary["req_total"]
    total_optional = summary["opt_total"]
    total_gt = total_required + total_optional

    # Calculate synonym impact
    synonym_conversions = summary["norm_tp"] - summary["strict_tp"]

    s_mic_p, s_mic_r, s_mic_f1 = summary["strict_micro"]
    s_mac_p, s_mac_r, s_mac_f1 = summary["strict_macro"]
    n_mic_p, n_mic_r, n_mic_f1 = summary["norm_micro"]
    n_mac_p, n_mac_r, n_mac_f1 = summary["norm_macro"]

    lines = [
        "# Evaluation Results: Job Description Skill Evaluator",
        "",
        "> **Metric Evaluation Report**  ",
        "> Computed from all 50 validated ground-truth job descriptions (`JD001`–`JD050`) following `reports/evaluation_methodology.md`.",
        "",
        "---",
        "",
        "## 1. Dataset & Ground-Truth Overview",
        "",
        "| Metric | Count | Details |",
        "| :--- | :---: | :--- |",
        f"| **Evaluated Job Descriptions** | {summary['jd_count']} | `JD001`–`JD050` (merged from Batches 1–5) |",
        f"| **Total Predicted Tags (Original)** | {total_predicted_orig} | Raw predictions in `original_model_tags` |",
        f"| **Total Predicted Tags (Normalized)** | {total_predicted_norm} | Set-based count after controlled synonym normalization |",
        f"| **Total Ground-Truth Skills** | {total_gt} | {total_required} required + {total_optional} optional approved skills |",
        "",
        "---",
        "",
        "## 2. Strict vs. Normalized Evaluation Results",
        "",
        "### Aggregate Counts (Micro Pools)",
        "",
        "| Evaluation Mode | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) |",
        "| :--- | :---: | :---: | :---: |",
        f"| **Strict (Exact Match)** | {summary['strict_tp']} | {summary['strict_fp']} | {summary['strict_fn']} |",
        f"| **Normalized (Synonym-Aware)** | {summary['norm_tp']} | {summary['norm_fp']} | {summary['norm_fn']} |",
        f"| **Change from Normalization** | +{synonym_conversions} | -{summary['strict_fp'] - summary['norm_fp']} | -{summary['strict_fn'] - summary['norm_fn']} |",
        "",
        "### Precision, Recall, and F1-Score",
        "",
        "> **Zero-Division Convention**: `zero_division = 0` is applied when a denominator (`TP + FP`, `TP + FN`, or `Precision + Recall`) is zero.",
        "",
        "| Evaluation Mode | Averaging | Precision | Recall | F1-Score | Underlying Ratio (Micro) |",
        "| :--- | :--- | :---: | :---: | :---: | :--- |",
        f"| **Strict (Exact Match)** | **Micro** | {s_mic_p:.4f} ({s_mic_p*100:.2f}%) | {s_mic_r:.4f} ({s_mic_r*100:.2f}%) | {s_mic_f1:.4f} ({s_mic_f1*100:.2f}%) | `P={summary['strict_tp']}/{summary['strict_tp']+summary['strict_fp']}`, `R={summary['strict_tp']}/{summary['strict_tp']+summary['strict_fn']}` |",
        f"| **Strict (Exact Match)** | **Macro** | {s_mac_p:.4f} ({s_mac_p*100:.2f}%) | {s_mac_r:.4f} ({s_mac_r*100:.2f}%) | {s_mac_f1:.4f} ({s_mac_f1*100:.2f}%) | Mean across {summary['jd_count']} JDs |",
        f"| **Normalized (Synonym-Aware)** | **Micro** | {n_mic_p:.4f} ({n_mic_p*100:.2f}%) | {n_mic_r:.4f} ({n_mic_r*100:.2f}%) | {n_mic_f1:.4f} ({n_mic_f1*100:.2f}%) | `P={summary['norm_tp']}/{summary['norm_tp']+summary['norm_fp']}`, `R={summary['norm_tp']}/{summary['norm_tp']+summary['norm_fn']}` |",
        f"| **Normalized (Synonym-Aware)** | **Macro** | {n_mac_p:.4f} ({n_mac_p*100:.2f}%) | {n_mac_r:.4f} ({n_mac_r*100:.2f}%) | {n_mac_f1:.4f} ({n_mac_f1*100:.2f}%) | Mean across {summary['jd_count']} JDs |",
        "",
        "---",
        "",
        "## 3. Required vs. Optional Skill Recall (Normalized)",
        "",
        "| Skill Priority | Correctly Predicted | Total Ground Truth | Recall | Missing Count (`FN`) |",
        "| :--- | :---: | :---: | :---: | :---: |",
        f"| **Required Skills** | {summary['req_matched']} | {summary['req_total']} | {summary['req_recall']:.4f} ({summary['req_recall']*100:.2f}%) | {summary['req_total'] - summary['req_matched']} |",
        f"| **Optional Skills** | {summary['opt_matched']} | {summary['opt_total']} | {summary['opt_recall']:.4f} ({summary['opt_recall']*100:.2f}%) | {summary['opt_total'] - summary['opt_matched']} |",
        f"| **Combined Ground Truth** | {summary['norm_tp']} | {total_gt} | {n_mic_r:.4f} ({n_mic_r*100:.2f}%) | {summary['norm_fn']} |",
        "",
        "---",
        "",
        "## 4. Key Analytical Observations",
        "",
        "### Impact of Controlled Synonym Normalization",
        f"- Normalizing controlled variants (`Excel` → `Microsoft Excel`, `JS` → `JavaScript`, `ML` → `Machine Learning`, `Financial Modeling` → `Financial Modelling`, `Node` → `Node.js`, `Postgres` → `PostgreSQL`, `API` → `REST APIs`, `Social Media` → `Social Media Marketing`) recovered **{synonym_conversions} predictions** that strict matching penalized as both a False Positive and a False Negative.",
        f"- Micro Precision rose from **{s_mic_p*100:.2f}%** ({summary['strict_tp']}/{summary['strict_tp']+summary['strict_fp']}) to **{n_mic_p*100:.2f}%** ({summary['norm_tp']}/{summary['norm_tp']+summary['norm_fp']}).",
        f"- Micro Recall rose from **{s_mic_r*100:.2f}%** ({summary['strict_tp']}/{summary['strict_tp']+summary['strict_fn']}) to **{n_mic_r*100:.2f}%** ({summary['norm_tp']}/{summary['norm_tp']+summary['norm_fn']}).",
        f"- Micro F1 improved by **{(n_mic_f1 - s_mic_f1)*100:.2f} percentage points** (from **{s_mic_f1*100:.2f}%** to **{n_mic_f1*100:.2f}%**).",
        "",
        "### Micro vs. Macro Metrics",
        f"- Under normalized evaluation, Micro F1 (**{n_mic_f1*100:.2f}%**) and Macro F1 (**{n_mac_f1*100:.2f}%**) track closely together, indicating balanced performance across job descriptions regardless of how many skills each posting requests.",
        "",
        "### Required vs. Optional Recall",
        f"- The model achieves substantially higher recall on **required skills** (**{summary['req_recall']*100:.2f}%**, {summary['req_matched']}/{summary['req_total']}) than on **optional skills** (**{summary['opt_recall']*100:.2f}%**, {summary['opt_matched']}/{summary['opt_total']}).",
        f"- Over half of all missed skills ({summary['opt_total'] - summary['opt_matched']} out of {summary['norm_fn']} total FNs) come from optional cues (*Nice to have*, *Bonus if*, *is a plus, not a must*), whereas {summary['req_total'] - summary['req_matched']} FNs are omitted required skills.",
        "",
        "### Remaining Errors",
        f"- Even after synonym normalization, **{summary['norm_fp']} False Positives** remain (driven by non-taxonomy soft skills and unsupported domain/company hallucinations), alongside **{summary['norm_fn']} False Negatives**.",
        "",
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    """Execute metric evaluation merging, validation, and calculation pipeline."""
    project_root = Path(__file__).resolve().parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    annotated_dir = project_root / "data" / "annotated"
    batches_dir = annotated_dir / "batches"
    results_dir = project_root / "results"
    reports_dir = project_root / "reports"

    try:
        approved_skills, jobs_df = load_reference_data(skills_path, jobs_path)
        merged_df, initial_errors = load_and_merge_batches(batches_dir)
        validation_errors = validate_merged_dataset(merged_df, jobs_df, approved_skills, initial_errors)

        if validation_errors:
            report_path = reports_dir / "validation_report.md"
            write_validation_report(validation_errors, report_path)
            print(f"Validation failed with {len(validation_errors)} error(s). See: {report_path}")
            sys.exit(1)

        # Save merged annotations only after validation succeeds
        merged_path = annotated_dir / "merged_annotations.csv"
        merged_df.to_csv(merged_path, index=False, encoding="utf-8")

        # Calculate metrics
        results_dir.mkdir(parents=True, exist_ok=True)
        per_jd_df = calculate_per_jd_metrics(merged_df)
        per_jd_path = results_dir / "per_job_metrics.csv"
        per_jd_df.to_csv(per_jd_path, index=False, encoding="utf-8")

        overall_df, summary = calculate_overall_metrics(per_jd_df)
        overall_path = results_dir / "overall_metrics.csv"
        overall_df.to_csv(overall_path, index=False, encoding="utf-8")

        results_md_path = reports_dir / "evaluation_results.md"
        generate_evaluation_report(merged_df, summary, results_md_path)

        print("Validation passed for all 50 job descriptions (JD001-JD050).")
        print(f"Saved: {merged_path}")
        print(f"Saved: {per_jd_path}")
        print(f"Saved: {overall_path}")
        print(f"Saved: {results_md_path}")
        print("\n--- Overall Evaluation Summary ---")
        print(overall_df.to_string(index=False))

    except Exception as exc:
        print(f"Error during evaluation pipeline: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
