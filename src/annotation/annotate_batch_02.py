"""Ground-truth annotation and verification script for Batch 2 (JD011-JD020).

Reads the approved taxonomy, original tagged job descriptions, and Batch 1
column schema, populates manual evidence-based annotations for JD011 through JD020
following reports/evaluation_methodology.md, runs quality verification checks, and
exports data/annotated/batches/batch_02.csv without altering source files or Batch 1.
"""

from pathlib import Path
import pandas as pd


BATCH_02_IDS = [f"JD{i:03d}" for i in range(11, 21)]

# Manual, evidence-based annotations for JD011-JD020 (prepared for human review)
BATCH_02_ANNOTATIONS = {
    "JD011": {
        "required_skills": "Data Cleaning; SQL; Tableau; Microsoft Excel; Power BI",
        "optional_skills": "Python",
        "normalized_model_tags": "SQL; Power BI; Data Cleaning; Leadership; Python; Tableau; Microsoft Excel",
        "correct_tags": "SQL; Power BI; Data Cleaning; Python; Tableau; Microsoft Excel",
        "wrong_tags": "Leadership",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You must be comfortable with Data Cleaning, SQL, Tableau, Microsoft Excel and Power BI." '
            'Optional: "Bonus if you have used Python." (correctly predicted). '
            'Wrong: "Leadership" is not mentioned in JD text and is outside approved taxonomy.'
        ),
    },
    "JD012": {
        "required_skills": "CSS; TypeScript; Git",
        "optional_skills": "HTML",
        "normalized_model_tags": "TypeScript; Kubernetes; CSS; Git",
        "correct_tags": "TypeScript; CSS; Git",
        "wrong_tags": "Kubernetes",
        "missing_required_skills": "",
        "missing_optional_skills": "HTML",
        "evidence_notes": (
            'Required: "You will use CSS, TypeScript and Git every day." '
            'Optional: "Bonus if you have used HTML." '
            'Wrong: "Kubernetes" is not mentioned in the JD text. '
            'Missing: HTML (optional).'
        ),
    },
    "JD013": {
        "required_skills": "Node.js; PostgreSQL; Python",
        "optional_skills": "Docker",
        "normalized_model_tags": "Problem Solving; Python; Node.js",
        "correct_tags": "Python; Node.js",
        "wrong_tags": "Problem Solving",
        "missing_required_skills": "PostgreSQL",
        "missing_optional_skills": "Docker",
        "evidence_notes": (
            'Required: "You will use Node.js, PostgreSQL and Python every day." '
            'Optional: "Nice to have: Docker." '
            'Normalization: "Node" -> "Node.js" supported by "Node.js" in text. '
            'Wrong: "Problem Solving" is unsupported and outside approved taxonomy. '
            'Missing: PostgreSQL (required) and Docker (optional). '
            'Ambiguity note: "build and test the APIs" mentions generic APIs without specifying REST APIs, '
            'so REST APIs is not added to ground truth.'
        ),
    },
    "JD014": {
        "required_skills": "Research; SEO; Content Writing",
        "optional_skills": "WordPress",
        "normalized_model_tags": "Research; SEO",
        "correct_tags": "Research; SEO",
        "wrong_tags": "",
        "missing_required_skills": "Content Writing",
        "missing_optional_skills": "WordPress",
        "evidence_notes": (
            'Required: "We need someone who knows Research, SEO and Content Writing." '
            'Optional: "WordPress is a plus, not a must." '
            'Missing: Content Writing (required) and WordPress (optional).'
        ),
    },
    "JD015": {
        "required_skills": "Email Marketing; Copywriting; Google Analytics; Canva",
        "optional_skills": "Social Media Marketing",
        "normalized_model_tags": "Email Marketing; Copywriting; Leadership; Google Analytics",
        "correct_tags": "Email Marketing; Copywriting; Google Analytics",
        "wrong_tags": "Leadership",
        "missing_required_skills": "Canva",
        "missing_optional_skills": "Social Media Marketing",
        "evidence_notes": (
            'Required: "You must be comfortable with Email Marketing, Copywriting, Google Analytics and Canva." '
            'Optional: "Bonus if you have used Social Media Marketing." '
            'Wrong: "Leadership" is unsupported and outside approved taxonomy. '
            'Missing: Canva (required) and Social Media Marketing (optional).'
        ),
    },
    "JD016": {
        "required_skills": "Prototyping; Figma; Design Systems",
        "optional_skills": "Wireframing",
        "normalized_model_tags": "Prototyping; Design Systems",
        "correct_tags": "Prototyping; Design Systems",
        "wrong_tags": "",
        "missing_required_skills": "Figma",
        "missing_optional_skills": "Wireframing",
        "evidence_notes": (
            'Required: "You must be comfortable with Prototyping, Figma and Design Systems." '
            'Optional: "Nice to have: Wireframing." '
            'Missing: Figma (required) and Wireframing (optional).'
        ),
    },
    "JD017": {
        "required_skills": "Tally; Accounting; Financial Modelling",
        "optional_skills": "GST",
        "normalized_model_tags": "Tally; Accounting; Financial Modelling",
        "correct_tags": "Tally; Accounting; Financial Modelling",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "GST",
        "evidence_notes": (
            'Required: "Required: Tally, Accounting and Financial Modelling." '
            'Optional: "Bonus if you have used GST." '
            'Normalization: "Financial Modeling" -> "Financial Modelling" (US/UK spelling supported by text). '
            'Missing: GST (optional).'
        ),
    },
    "JD018": {
        "required_skills": "Machine Learning; Pandas; SQL; PyTorch",
        "optional_skills": "Statistics",
        "normalized_model_tags": "Pandas; SQL; Machine Learning; PyTorch; Blockchain",
        "correct_tags": "Pandas; SQL; Machine Learning; PyTorch",
        "wrong_tags": "Blockchain",
        "missing_required_skills": "",
        "missing_optional_skills": "Statistics",
        "evidence_notes": (
            'Required: "Required: Machine Learning, Pandas, SQL and PyTorch." '
            'Optional: "Bonus if you have used Statistics." '
            'Wrong: "Blockchain" is not mentioned in the JD text. '
            'Missing: Statistics (optional).'
        ),
    },
    "JD019": {
        "required_skills": "Microsoft Excel; Customer Support; Written English",
        "optional_skills": "Zendesk",
        "normalized_model_tags": "Microsoft Excel; Teamwork; Customer Support",
        "correct_tags": "Microsoft Excel; Customer Support",
        "wrong_tags": "Teamwork",
        "missing_required_skills": "Written English",
        "missing_optional_skills": "Zendesk",
        "evidence_notes": (
            'Required: "We need someone who knows Microsoft Excel, Customer Support and Written English." '
            'Optional: "Bonus if you have used Zendesk." '
            'Wrong: "Teamwork" is unsupported and outside approved taxonomy. '
            'Missing: Written English (required) and Zendesk (optional).'
        ),
    },
    "JD020": {
        "required_skills": "Recruiting; Microsoft Excel; Interviewing",
        "optional_skills": "HR Operations",
        "normalized_model_tags": "Recruiting; Interviewing; Microsoft Excel",
        "correct_tags": "Recruiting; Interviewing; Microsoft Excel",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "HR Operations",
        "evidence_notes": (
            'Required: "We need someone who knows Recruiting, Microsoft Excel and Interviewing." '
            'Optional: "HR Operations is a plus, not a must." '
            'Normalization: "Excel" -> "Microsoft Excel" directly supported by text. '
            'Missing: HR Operations (optional).'
        ),
    },
}


def split_skills(cell_value: str) -> list[str]:
    """Split a semicolon-separated skill string into a clean list."""
    if not cell_value or not isinstance(cell_value, str):
        return []
    return [item.strip() for item in cell_value.split(";") if item.strip()]


def load_inputs(
    skills_path: Path, jobs_path: Path, batch1_path: Path
) -> tuple[set[str], pd.DataFrame, list[str]]:
    """Load approved skills, source job descriptions, and Batch 1 column order."""
    for file_path in (skills_path, jobs_path, batch1_path):
        if not file_path.exists():
            raise FileNotFoundError(f"Required input file not found: {file_path}")

    skills_df = pd.read_csv(skills_path)
    jobs_df = pd.read_csv(jobs_path, keep_default_na=False)
    batch1_df = pd.read_csv(batch1_path, keep_default_na=False)

    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())
    column_order = batch1_df.columns.tolist()
    return approved_skills, jobs_df, column_order


def build_batch_02(jobs_df: pd.DataFrame, column_order: list[str]) -> pd.DataFrame:
    """Filter source JDs to JD011-JD020 and populate annotations in Batch 1 column order."""
    batch_df = jobs_df[jobs_df["jd_id"].isin(BATCH_02_IDS)].copy().reset_index(drop=True)

    # Preserve original model tags column name from evaluation schema
    batch_df["original_model_tags"] = batch_df["model_tags"]

    annotation_cols = [
        "required_skills",
        "optional_skills",
        "normalized_model_tags",
        "correct_tags",
        "wrong_tags",
        "missing_required_skills",
        "missing_optional_skills",
        "evidence_notes",
    ]
    for col in annotation_cols:
        batch_df[col] = ""

    for idx, row in batch_df.iterrows():
        jid = row["jd_id"]
        if jid not in BATCH_02_ANNOTATIONS:
            raise ValueError(f"Missing annotation entry for {jid}")
        for col, val in BATCH_02_ANNOTATIONS[jid].items():
            batch_df.at[idx, col] = val

    return batch_df[column_order]


def verify_batch_02(
    batch_df: pd.DataFrame, jobs_df: pd.DataFrame, approved_skills: set[str]
) -> None:
    """Verify all Batch 2 quality and consistency criteria."""
    assert len(batch_df) == 10, f"Expected 10 rows, got {len(batch_df)}"
    assert batch_df["jd_id"].tolist() == BATCH_02_IDS, "JD011-JD020 order or ID mismatch."

    expected_source = jobs_df[jobs_df["jd_id"].isin(BATCH_02_IDS)].reset_index(drop=True)
    assert (batch_df["description"] == expected_source["description"]).all(), "Descriptions modified."
    assert (batch_df["original_model_tags"] == expected_source["model_tags"]).all(), "Model tags modified."

    for _, row in batch_df.iterrows():
        jid = row["jd_id"]
        req = set(split_skills(row["required_skills"]))
        opt = set(split_skills(row["optional_skills"]))
        norm = set(split_skills(row["normalized_model_tags"]))
        corr = set(split_skills(row["correct_tags"]))
        wrong = set(split_skills(row["wrong_tags"]))
        miss_req = set(split_skills(row["missing_required_skills"]))
        miss_opt = set(split_skills(row["missing_optional_skills"]))
        notes = str(row["evidence_notes"]).strip()

        # Ground-truth, correct, and missing skills must belong to approved taxonomy
        for col_name, skill_set in [
            ("required_skills", req),
            ("optional_skills", opt),
            ("correct_tags", corr),
            ("missing_required_skills", miss_req),
            ("missing_optional_skills", miss_opt),
        ]:
            unapproved = skill_set - approved_skills
            assert not unapproved, f"{jid} {col_name} contains unapproved skills: {unapproved}"

        assert notes, f"{jid} is missing evidence_notes."
        assert not (req & opt), f"{jid} has overlap between required and optional skills."
        assert not (corr & wrong), f"{jid} has overlap between correct_tags and wrong_tags."
        assert corr | wrong == norm, (
            f"{jid}: correct_tags + wrong_tags ({corr | wrong}) != normalized_model_tags ({norm})."
        )
        assert corr <= (req | opt), f"{jid}: correct_tags {corr} not in ground truth {req | opt}."
        assert miss_req == (req - norm), f"{jid}: missing_required_skills mismatch."
        assert miss_opt == (opt - norm), f"{jid}: missing_optional_skills mismatch."

    print("All quality verification checks passed for JD011-JD020.")


def main() -> None:
    """Create and verify data/annotated/batches/batch_02.csv."""
    project_root = Path(__file__).resolve().parent.parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    batch1_path = project_root / "data" / "annotated" / "batches" / "batch_01.csv"
    output_path = project_root / "data" / "annotated" / "batches" / "batch_02.csv"

    try:
        approved_skills, jobs_df, column_order = load_inputs(skills_path, jobs_path, batch1_path)
        batch2_df = build_batch_02(jobs_df, column_order)
        verify_batch_02(batch2_df, jobs_df, approved_skills)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        batch2_df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported Batch 2 annotations to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
