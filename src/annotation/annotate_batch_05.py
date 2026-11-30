"""Ground-truth annotation and verification script for Batch 5 (JD041-JD050).

Reads the approved taxonomy, original tagged job descriptions, and Batch 1
column schema, populates manual evidence-based annotations for JD041 through JD050
following reports/evaluation_methodology.md, runs quality verification checks, and
exports data/annotated/batches/batch_05.csv without modifying source or prior files.
"""

from pathlib import Path
import pandas as pd


BATCH_05_IDS = [f"JD{i:03d}" for i in range(41, 51)]

# Manual, evidence-based annotations for JD041-JD050 (prepared for human review)
BATCH_05_ANNOTATIONS = {
    "JD041": {
        "required_skills": "Power BI; Data Cleaning; Microsoft Excel",
        "optional_skills": "SQL",
        "normalized_model_tags": "Machine Learning; Data Cleaning; Microsoft Excel",
        "correct_tags": "Data Cleaning; Microsoft Excel",
        "wrong_tags": "Machine Learning",
        "missing_required_skills": "Power BI",
        "missing_optional_skills": "SQL",
        "evidence_notes": (
            'Required: "You must be comfortable with Power BI, Data Cleaning and Microsoft Excel." '
            'Optional: "Bonus if you have used SQL." '
            'Wrong: "Machine Learning" is not mentioned in the JD text. '
            'Missing: Power BI (required) and SQL (optional).'
        ),
    },
    "JD042": {
        "required_skills": "JavaScript; React; Git",
        "optional_skills": "CSS",
        "normalized_model_tags": "JavaScript; Git; React",
        "correct_tags": "JavaScript; Git; React",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "CSS",
        "evidence_notes": (
            'Required: "We need someone who knows JavaScript, React and Git." '
            'Optional: "CSS is a plus, not a must." '
            'Missing: CSS (optional).'
        ),
    },
    "JD043": {
        "required_skills": "REST APIs; PostgreSQL; Node.js",
        "optional_skills": "Git",
        "normalized_model_tags": "Node.js; Git",
        "correct_tags": "Node.js; Git",
        "wrong_tags": "",
        "missing_required_skills": "REST APIs; PostgreSQL",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "Required: REST APIs, PostgreSQL and Node.js." '
            'Optional: "Nice to have: Git." (correctly predicted). '
            'Normalization: "Node" -> "Node.js" directly supported by "Node.js" in text. '
            'Missing: REST APIs and PostgreSQL (required).'
        ),
    },
    "JD044": {
        "required_skills": "SEO; Content Writing; Copy Editing",
        "optional_skills": "Research",
        "normalized_model_tags": "SAP; Research; Content Writing; SEO",
        "correct_tags": "Research; Content Writing; SEO",
        "wrong_tags": "SAP",
        "missing_required_skills": "Copy Editing",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "Required: SEO, Content Writing and Copy Editing." '
            'Optional: "Bonus if you have used Research." (correctly predicted). '
            'Wrong: "SAP" is not mentioned in the JD text. '
            'Missing: Copy Editing (required).'
        ),
    },
    "JD045": {
        "required_skills": "Copywriting; Email Marketing; Social Media Marketing",
        "optional_skills": "Canva",
        "normalized_model_tags": "Email Marketing; Social Media Marketing",
        "correct_tags": "Email Marketing; Social Media Marketing",
        "wrong_tags": "",
        "missing_required_skills": "Copywriting",
        "missing_optional_skills": "Canva",
        "evidence_notes": (
            'Required: "You will use Copywriting, Email Marketing and Social Media Marketing every day." '
            'Optional: "Nice to have: Canva." '
            'Normalization: "Social Media" -> "Social Media Marketing" supported by explicit '
            '"Social Media Marketing" and "run campaigns" context in text. '
            'Missing: Copywriting (required) and Canva (optional).'
        ),
    },
    "JD046": {
        "required_skills": "User Research; Design Systems; Figma; Prototyping",
        "optional_skills": "Wireframing",
        "normalized_model_tags": "Wireframing; Prototyping; User Research; Problem Solving",
        "correct_tags": "Wireframing; Prototyping; User Research",
        "wrong_tags": "Problem Solving",
        "missing_required_skills": "Design Systems; Figma",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use User Research, Design Systems, Figma and Prototyping every day." '
            'Optional: "Nice to have: Wireframing." (correctly predicted). '
            'Wrong: "Problem Solving" is unsupported and outside approved taxonomy. '
            'Missing: Design Systems and Figma (required).'
        ),
    },
    "JD047": {
        "required_skills": "Tally; Financial Modelling; GST; Microsoft Excel",
        "optional_skills": "Accounting",
        "normalized_model_tags": "Accounting; Microsoft Excel; SAP; Tally; GST; Financial Modelling",
        "correct_tags": "Accounting; Microsoft Excel; Tally; GST; Financial Modelling",
        "wrong_tags": "SAP",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Tally, Financial Modelling, GST and Microsoft Excel every day." '
            'Optional: "Nice to have: Accounting." (correctly predicted). '
            'Normalization: "Excel" -> "Microsoft Excel" and "Financial Modeling" -> "Financial Modelling" '
            'both directly supported by text. '
            'Wrong: "SAP" is not mentioned in the JD text.'
        ),
    },
    "JD048": {
        "required_skills": "Pandas; Python; Machine Learning; SQL; Statistics",
        "optional_skills": "PyTorch",
        "normalized_model_tags": "PyTorch; SQL; Statistics; Python; Pandas; Machine Learning",
        "correct_tags": "PyTorch; SQL; Statistics; Python; Pandas; Machine Learning",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Pandas, Python, Machine Learning, SQL and Statistics every day." '
            'Optional: "Bonus if you have used PyTorch." (correctly predicted). '
            'Normalization: "ML" -> "Machine Learning" directly supported by "Machine Learning" in text.'
        ),
    },
    "JD049": {
        "required_skills": "Microsoft Excel; Customer Support; Written English",
        "optional_skills": "Zendesk",
        "normalized_model_tags": "Written English; Zendesk",
        "correct_tags": "Written English; Zendesk",
        "wrong_tags": "",
        "missing_required_skills": "Microsoft Excel; Customer Support",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Microsoft Excel, Customer Support and Written English every day." '
            'Optional: "Zendesk is a plus, not a must." (correctly predicted). '
            'Missing: Microsoft Excel and Customer Support (required).'
        ),
    },
    "JD050": {
        "required_skills": "HR Operations; Microsoft Excel; Recruiting",
        "optional_skills": "Interviewing",
        "normalized_model_tags": "Interviewing; Microsoft Excel; HR Operations; Recruiting",
        "correct_tags": "Interviewing; Microsoft Excel; HR Operations; Recruiting",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "Required: HR Operations, Microsoft Excel and Recruiting." '
            'Optional: "Nice to have: Interviewing." (correctly predicted). '
            'Normalization: "Excel" -> "Microsoft Excel" directly supported by text.'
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
    """Load approved skills, source job descriptions, and column order from Batch 1."""
    for file_path in (skills_path, jobs_path, batch1_path):
        if not file_path.exists():
            raise FileNotFoundError(f"Required input file not found: {file_path}")

    skills_df = pd.read_csv(skills_path)
    jobs_df = pd.read_csv(jobs_path, keep_default_na=False)
    batch1_df = pd.read_csv(batch1_path, keep_default_na=False)

    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())
    column_order = batch1_df.columns.tolist()
    return approved_skills, jobs_df, column_order


def build_batch_05(jobs_df: pd.DataFrame, column_order: list[str]) -> pd.DataFrame:
    """Filter source JDs to JD041-JD050 and populate annotations in exact column order."""
    batch_df = jobs_df[jobs_df["jd_id"].isin(BATCH_05_IDS)].copy().reset_index(drop=True)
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
        if jid not in BATCH_05_ANNOTATIONS:
            raise ValueError(f"Missing annotation entry for {jid}")
        for col, val in BATCH_05_ANNOTATIONS[jid].items():
            batch_df.at[idx, col] = val

    return batch_df[column_order]


def verify_batch_05(
    batch_df: pd.DataFrame, jobs_df: pd.DataFrame, approved_skills: set[str]
) -> None:
    """Verify all Batch 5 quality and consistency rules."""
    assert len(batch_df) == 10, f"Expected 10 rows, got {len(batch_df)}"
    assert batch_df["jd_id"].tolist() == BATCH_05_IDS, "JD041-JD050 order or ID mismatch."

    expected_source = jobs_df[jobs_df["jd_id"].isin(BATCH_05_IDS)].reset_index(drop=True)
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

    print("All quality verification checks passed for JD041-JD050.")


def main() -> None:
    """Create and verify data/annotated/batches/batch_05.csv."""
    project_root = Path(__file__).resolve().parent.parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    batch1_path = project_root / "data" / "annotated" / "batches" / "batch_01.csv"
    output_path = project_root / "data" / "annotated" / "batches" / "batch_05.csv"

    try:
        approved_skills, jobs_df, column_order = load_inputs(skills_path, jobs_path, batch1_path)
        batch5_df = build_batch_05(jobs_df, column_order)
        verify_batch_05(batch5_df, jobs_df, approved_skills)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        batch5_df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported Batch 5 annotations to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
