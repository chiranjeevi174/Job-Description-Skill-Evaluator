"""Create the manual ground-truth annotation template.

This script loads the approved skill taxonomy and tagged job descriptions,
validates their structure, preserves the original JD fields and model tags,
adds empty annotation columns, and writes the template to
`data/annotated/annotation_template.csv`.
"""

from pathlib import Path
import pandas as pd


def load_input_datasets(skills_path: Path, jobs_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the approved skills CSV and job descriptions CSV with basic validation."""
    if not skills_path.exists():
        raise FileNotFoundError(f"Approved skills file not found: {skills_path}")
    if not jobs_path.exists():
        raise FileNotFoundError(f"Job descriptions file not found: {jobs_path}")

    try:
        skills_df = pd.read_csv(skills_path)
        jobs_df = pd.read_csv(jobs_path)
    except Exception as exc:
        raise RuntimeError(f"Error reading input CSV files: {exc}") from exc

    # Validate expected columns
    if "skill" not in skills_df.columns:
        raise ValueError(f"Expected 'skill' column in {skills_path}, found {list(skills_df.columns)}")

    required_job_cols = ["jd_id", "title", "company", "description", "model_tags"]
    missing_cols = [col for col in required_job_cols if col not in jobs_df.columns]
    if missing_cols:
        raise ValueError(f"Missing columns in {jobs_path}: {missing_cols}")

    return skills_df, jobs_df


def build_annotation_template(jobs_df: pd.DataFrame) -> pd.DataFrame:
    """Create the annotation DataFrame preserving original JD data and empty annotation columns."""
    # Start with preserved source columns
    template_df = pd.DataFrame({
        "jd_id": jobs_df["jd_id"],
        "title": jobs_df["title"],
        "company": jobs_df["company"],
        "description": jobs_df["description"],
        "required_skills": "",
        "optional_skills": "",
        "original_model_tags": jobs_df["model_tags"],
        "normalized_model_tags": "",
        "correct_tags": "",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": "",
    })

    return template_df


def save_annotation_template(template_df: pd.DataFrame, output_path: Path) -> None:
    """Save the annotation template DataFrame to CSV."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        template_df.to_csv(output_path, index=False, encoding="utf-8")
    except Exception as exc:
        raise RuntimeError(f"Failed to save annotation template to {output_path}: {exc}") from exc


def main() -> None:
    """Run the annotation template creation pipeline."""
    # Resolve paths relative to project root (parent of src/)
    project_root = Path(__file__).resolve().parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    output_path = project_root / "data" / "annotated" / "annotation_template.csv"

    try:
        skills_df, jobs_df = load_input_datasets(skills_path, jobs_path)
        approved_skill_count = skills_df["skill"].dropna().nunique()

        template_df = build_annotation_template(jobs_df)
        save_annotation_template(template_df, output_path)

        print(f"Loaded {approved_skill_count} unique approved skills from {skills_path.name}.")
        print(f"Created annotation template with {len(template_df)} rows and {len(template_df.columns)} columns.")
        print(f"Saved template to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
