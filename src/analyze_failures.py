"""Analyze model failure patterns and synonym impacts from evaluation outputs.

Error Analysis: Failure Analysis and Improvement Proposal.
Reads the approved taxonomy, merged annotations, per-job metrics, and overall
metrics, computes exact counts and representative examples for the three core
failure patterns plus synonym variations, and prints a structured diagnostic summary.
"""

from pathlib import Path
import pandas as pd


def split_skills(cell_value: str) -> list[str]:
    """Split a semicolon-delimited string into stripped non-empty items."""
    if not cell_value or not isinstance(cell_value, str):
        return []
    return [item.strip() for item in cell_value.split(";") if item.strip()]


def load_evaluation_data(
    project_root: Path,
) -> tuple[set[str], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load approved skills, merged annotations, per-job metrics, and overall metrics."""
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    merged_path = project_root / "data" / "annotated" / "merged_annotations.csv"
    per_jd_path = project_root / "results" / "per_job_metrics.csv"
    overall_path = project_root / "results" / "overall_metrics.csv"

    for path in (skills_path, merged_path, per_jd_path, overall_path):
        if not path.exists():
            raise FileNotFoundError(f"Required file not found: {path}")

    skills_df = pd.read_csv(skills_path)
    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())

    merged_df = pd.read_csv(merged_path, keep_default_na=False)
    per_jd_df = pd.read_csv(per_jd_path)
    overall_df = pd.read_csv(overall_path, keep_default_na=False)

    return approved_skills, merged_df, per_jd_df, overall_df


def analyze_out_of_taxonomy_errors(
    merged_df: pd.DataFrame, approved_skills: set[str]
) -> dict:
    """Pattern 1: Count wrong_tags that are outside the approved skill taxonomy."""
    tag_counts: dict[str, int] = {}
    affected_jds: list[dict] = []

    for _, row in merged_df.iterrows():
        wrong_tags = split_skills(row["wrong_tags"])
        out_of_tax = [tag for tag in wrong_tags if tag not in approved_skills]
        if out_of_tax:
            affected_jds.append({
                "jd_id": row["jd_id"],
                "title": row["title"],
                "tags": out_of_tax,
                "description": row["description"],
            })
            for tag in out_of_tax:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

    return {
        "total_errors": sum(tag_counts.values()),
        "affected_jd_count": len(affected_jds),
        "tag_counts": dict(sorted(tag_counts.items(), key=lambda x: (-x[1], x[0]))),
        "affected_jds": affected_jds,
    }


def analyze_unsupported_approved_errors(
    merged_df: pd.DataFrame, approved_skills: set[str]
) -> dict:
    """Pattern 2: Count wrong_tags that belong to the approved taxonomy but lack text support."""
    wrong_counts: dict[str, int] = {}
    affected_jds: list[dict] = []

    for _, row in merged_df.iterrows():
        wrong_tags = split_skills(row["wrong_tags"])
        unsupported_approved = [tag for tag in wrong_tags if tag in approved_skills]
        if unsupported_approved:
            affected_jds.append({
                "jd_id": row["jd_id"],
                "title": row["title"],
                "company": row["company"],
                "tags": unsupported_approved,
                "description": row["description"],
            })
            for tag in unsupported_approved:
                wrong_counts[tag] = wrong_counts.get(tag, 0) + 1

    # Also check how many times each flagged skill was predicted correctly elsewhere
    skill_validity = {}
    for skill in sorted(wrong_counts.keys()):
        correct_jds = [
            row["jd_id"]
            for _, row in merged_df.iterrows()
            if skill in split_skills(row["correct_tags"])
        ]
        wrong_jds = [
            row["jd_id"]
            for _, row in merged_df.iterrows()
            if skill in split_skills(row["wrong_tags"])
        ]
        skill_validity[skill] = {
            "correct_count": len(correct_jds),
            "correct_jds": correct_jds,
            "wrong_count": len(wrong_jds),
            "wrong_jds": wrong_jds,
        }

    return {
        "total_errors": sum(wrong_counts.values()),
        "affected_jd_count": len(affected_jds),
        "tag_counts": dict(sorted(wrong_counts.items(), key=lambda x: (-x[1], x[0]))),
        "skill_validity": skill_validity,
        "affected_jds": affected_jds,
    }


def analyze_missing_skills(merged_df: pd.DataFrame) -> dict:
    """Pattern 3: Count missing required and optional skills and check cue/length patterns."""
    missing_req_counts: dict[str, int] = {}
    missing_opt_counts: dict[str, int] = {}
    req_affected_jds: list[dict] = []
    opt_affected_jds: list[dict] = []
    any_missing_jds: set[str] = set()

    by_required_length: dict[int, dict[str, int]] = {}
    by_optional_cue = {
        "Nice to have": {"total_jds": 0, "missed_jds": 0},
        "Bonus if": {"total_jds": 0, "missed_jds": 0},
        "is a plus": {"total_jds": 0, "missed_jds": 0},
    }

    for _, row in merged_df.iterrows():
        jid = row["jd_id"]
        req_skills = split_skills(row["required_skills"])
        miss_req = split_skills(row["missing_required_skills"])
        miss_opt = split_skills(row["missing_optional_skills"])
        desc = row["description"]

        req_len = len(req_skills)
        if req_len not in by_required_length:
            by_required_length[req_len] = {"jds": 0, "total_required": 0, "missed_required": 0}
        by_required_length[req_len]["jds"] += 1
        by_required_length[req_len]["total_required"] += req_len
        by_required_length[req_len]["missed_required"] += len(miss_req)

        for cue in by_optional_cue:
            if cue in desc:
                by_optional_cue[cue]["total_jds"] += 1
                by_optional_cue[cue]["missed_jds"] += len(miss_opt)

        if miss_req:
            any_missing_jds.add(jid)
            req_affected_jds.append({
                "jd_id": jid,
                "title": row["title"],
                "required_count": req_len,
                "missing": miss_req,
                "description": desc,
            })
            for skill in miss_req:
                missing_req_counts[skill] = missing_req_counts.get(skill, 0) + 1

        if miss_opt:
            any_missing_jds.add(jid)
            opt_affected_jds.append({
                "jd_id": jid,
                "title": row["title"],
                "missing": miss_opt,
                "description": desc,
            })
            for skill in miss_opt:
                missing_opt_counts[skill] = missing_opt_counts.get(skill, 0) + 1

    return {
        "total_missing": sum(missing_req_counts.values()) + sum(missing_opt_counts.values()),
        "total_affected_jds": len(any_missing_jds),
        "missing_required_total": sum(missing_req_counts.values()),
        "missing_required_jd_count": len(req_affected_jds),
        "missing_required_counts": dict(sorted(missing_req_counts.items(), key=lambda x: (-x[1], x[0]))),
        "missing_optional_total": sum(missing_opt_counts.values()),
        "missing_optional_jd_count": len(opt_affected_jds),
        "missing_optional_counts": dict(sorted(missing_opt_counts.items(), key=lambda x: (-x[1], x[0]))),
        "by_required_length": dict(sorted(by_required_length.items())),
        "by_optional_cue": by_optional_cue,
        "req_affected_jds": req_affected_jds,
        "opt_affected_jds": opt_affected_jds,
    }


def analyze_synonym_variations(merged_df: pd.DataFrame) -> dict:
    """Count surface-form synonym/spelling mappings between original and normalized tags."""
    mapping_jds: dict[str, list[str]] = {}

    for _, row in merged_df.iterrows():
        orig = split_skills(row["original_model_tags"])
        norm = split_skills(row["normalized_model_tags"])
        for orig_tag, norm_tag in zip(orig, norm):
            if orig_tag != norm_tag:
                label = f"{orig_tag} -> {norm_tag}"
                mapping_jds.setdefault(label, []).append(row["jd_id"])

    return {
        "total_synonym_instances": sum(len(jids) for jids in mapping_jds.values()),
        "distinct_mappings": len(mapping_jds),
        "mappings": dict(sorted(mapping_jds.items(), key=lambda x: (-len(x[1]), x[0]))),
    }


def print_failure_summary(
    overall_df: pd.DataFrame,
    p1: dict,
    p2: dict,
    p3: dict,
    syn: dict,
) -> None:
    """Print structured failure statistics to stdout for verification."""
    print("=" * 78)
    print("ERROR ANALYSIS DIAGNOSTIC SUMMARY")
    print("=" * 78)

    print("\n[OVERALL METRICS REFERENCE]")
    print(overall_df[["evaluation_mode", "averaging", "total_tp", "total_fp", "total_fn", "precision", "recall", "f1_score"]].to_string(index=False))

    print("\n[PATTERN 1: OUT-OF-TAXONOMY BEHAVIORAL PREDICTIONS]")
    print(f"Total FP Errors: {p1['total_errors']} across {p1['affected_jd_count']} JDs")
    for tag, count in p1["tag_counts"].items():
        jids = [item["jd_id"] for item in p1["affected_jds"] if tag in item["tags"]]
        print(f"  - {tag}: {count} ({', '.join(jids)})")

    print("\n[PATTERN 2: UNSUPPORTED APPROVED-SKILL PREDICTIONS]")
    print(f"Total FP Errors: {p2['total_errors']} across {p2['affected_jd_count']} JDs")
    for skill, info in p2["skill_validity"].items():
        print(
            f"  - {skill}: {info['wrong_count']} wrong ({', '.join(info['wrong_jds'])}), "
            f"{info['correct_count']} correct ({', '.join(info['correct_jds']) or 'none'})"
        )

    print("\n[PATTERN 3: MISSING SKILL EXTRACTION]")
    print(f"Total FN Errors: {p3['total_missing']} across {p3['total_affected_jds']} JDs")
    print(f"  - Missing Required: {p3['missing_required_total']} across {p3['missing_required_jd_count']} JDs")
    print(f"  - Missing Optional: {p3['missing_optional_total']} across {p3['missing_optional_jd_count']} JDs")
    print("  - Missing Required by List Length:")
    for length, stats in p3["by_required_length"].items():
        rate = stats["missed_required"] / stats["total_required"] * 100
        print(f"      {length} skills ({stats['jds']} JDs): {stats['missed_required']}/{stats['total_required']} missed ({rate:.1f}%)")
    print("  - Missing Optional by Cue Phrase:")
    for cue, stats in p3["by_optional_cue"].items():
        rate = stats["missed_jds"] / stats["total_jds"] * 100
        print(f"      '{cue}': {stats['missed_jds']}/{stats['total_jds']} missed ({rate:.1f}%)")

    print("\n[SYNONYM NORMALIZATION SUMMARY]")
    print(f"Total Recovered Synonym Instances: {syn['total_synonym_instances']} across {syn['distinct_mappings']} mappings")
    for label, jids in syn["mappings"].items():
        print(f"  - {label}: {len(jids)} ({', '.join(jids)})")

    print("\n" + "=" * 78)


def main() -> None:
    """Run failure analysis across merged evaluation outputs."""
    project_root = Path(__file__).resolve().parent.parent

    try:
        approved_skills, merged_df, _, overall_df = load_evaluation_data(project_root)
        p1 = analyze_out_of_taxonomy_errors(merged_df, approved_skills)
        p2 = analyze_unsupported_approved_errors(merged_df, approved_skills)
        p3 = analyze_missing_skills(merged_df)
        syn = analyze_synonym_variations(merged_df)
        print_failure_summary(overall_df, p1, p2, p3, syn)
    except Exception as exc:
        print(f"Error during failure analysis: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
