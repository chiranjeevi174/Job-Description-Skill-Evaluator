"""Ground-truth annotation and verification script for Batch 4 (JD031-JD040).

Reads the approved taxonomy, original tagged job descriptions, and Batch 1
column schema, populates manual evidence-based annotations for JD031 through JD040
following reports/evaluation_methodology.md, runs quality verification checks, and
exports data/annotated/batches/batch_04.csv without modifying source or prior files.
"""

from pathlib import Path
import pandas as pd


BATCH_04_IDS = [f"JD{i:03d}" for i in range(31, 41)]

# Manual, evidence-based annotations for JD031-JD040 (prepared for human review)
BATCH_04_ANNOTATIONS = {
    "JD031": {
        "required_skills": "Data Cleaning; Microsoft Excel; Python; Statistics",
        "optional_skills": "SQL",
        "normalized_model_tags": "Data Cleaning; Python; Communication; Microsoft Excel; Statistics",
        "correct_tags": "Data Cleaning; Python; Microsoft Excel; Statistics",
        "wrong_tags": "Communication",
        "missing_required_skills": "",
        "missing_optional_skills": "SQL",
        "evidence_notes": (
            'Required: "You will use Data Cleaning, Microsoft Excel, Python and Statistics every day." '
            'Optional: "SQL is a plus, not a must." '
            'Normalization: "Excel" -> "Microsoft Excel" directly supported by text. '
            'Wrong: "Communication" is outside approved taxonomy despite boilerplate "Good communication matters in this team." '
            'Missing: SQL (optional).'
        ),
    },
    "JD032": {
        "required_skills": "React; HTML; JavaScript; Git",
        "optional_skills": "CSS",
        "normalized_model_tags": "HTML; Git; React; JavaScript",
        "correct_tags": "HTML; Git; React; JavaScript",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "CSS",
        "evidence_notes": (
            'Required: "You will use React, HTML, JavaScript and Git every day." '
            'Optional: "Bonus if you have used CSS." '
            'Missing: CSS (optional).'
        ),
    },
    "JD033": {
        "required_skills": "Python; Node.js; PostgreSQL; Git",
        "optional_skills": "REST APIs",
        "normalized_model_tags": "Node.js; PostgreSQL; Python; Git",
        "correct_tags": "Node.js; PostgreSQL; Python; Git",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "REST APIs",
        "evidence_notes": (
            'Required: "Required: Python, Node.js, PostgreSQL and Git." '
            'Optional: "Nice to have: REST APIs." (kept optional per explicit cue despite generic "APIs" in overview). '
            'Normalization: "Postgres" -> "PostgreSQL" directly supported by text. '
            'Missing: REST APIs (optional).'
        ),
    },
    "JD034": {
        "required_skills": "WordPress; Research; Content Writing",
        "optional_skills": "SEO",
        "normalized_model_tags": "WordPress; Content Writing; Research; SEO",
        "correct_tags": "WordPress; Content Writing; Research; SEO",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use WordPress, Research and Content Writing every day." '
            'Optional: "Nice to have: SEO." (correctly predicted).'
        ),
    },
    "JD035": {
        "required_skills": "Email Marketing; Google Analytics; Copywriting; Canva",
        "optional_skills": "Social Media Marketing",
        "normalized_model_tags": "Google Analytics; Canva; Blockchain; Email Marketing; Social Media Marketing; Copywriting",
        "correct_tags": "Google Analytics; Canva; Email Marketing; Social Media Marketing; Copywriting",
        "wrong_tags": "Blockchain",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Email Marketing, Google Analytics, Copywriting and Canva every day." '
            'Optional: "Nice to have: Social Media Marketing." (correctly predicted). '
            'Wrong: "Blockchain" is not mentioned in the JD text.'
        ),
    },
    "JD036": {
        "required_skills": "User Research; Figma; Wireframing",
        "optional_skills": "Design Systems",
        "normalized_model_tags": "Wireframing; Figma; User Research",
        "correct_tags": "Wireframing; Figma; User Research",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "Design Systems",
        "evidence_notes": (
            'Required: "Required: User Research, Figma and Wireframing." '
            'Optional: "Design Systems is a plus, not a must." '
            'Missing: Design Systems (optional).'
        ),
    },
    "JD037": {
        "required_skills": "Financial Modelling; Tally; Accounting",
        "optional_skills": "GST",
        "normalized_model_tags": "Financial Modelling; Accounting; Tally",
        "correct_tags": "Financial Modelling; Accounting; Tally",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "GST",
        "evidence_notes": (
            'Required: "You will use Financial Modelling, Tally and Accounting every day." '
            'Optional: "Bonus if you have used GST." '
            'Missing: GST (optional).'
        ),
    },
    "JD038": {
        "required_skills": "Pandas; SQL; Python; PyTorch; Statistics",
        "optional_skills": "Machine Learning",
        "normalized_model_tags": "SQL; Python; Machine Learning; Pandas; PyTorch; Statistics",
        "correct_tags": "SQL; Python; Machine Learning; Pandas; PyTorch; Statistics",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You must be comfortable with Pandas, SQL, Python, PyTorch and Statistics." '
            'Optional: "Bonus if you have used Machine Learning." (correctly predicted; classified optional per text despite job title).'
        ),
    },
    "JD039": {
        "required_skills": "Microsoft Excel; Customer Support; Written English",
        "optional_skills": "Zendesk",
        "normalized_model_tags": "Zendesk; Written English; Microsoft Excel; Teamwork; Customer Support",
        "correct_tags": "Zendesk; Written English; Microsoft Excel; Customer Support",
        "wrong_tags": "Teamwork",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Microsoft Excel, Customer Support and Written English every day." '
            'Optional: "Zendesk is a plus, not a must." (correctly predicted). '
            'Wrong: "Teamwork" is unsupported and outside approved taxonomy.'
        ),
    },
    "JD040": {
        "required_skills": "Recruiting; Interviewing; Microsoft Excel",
        "optional_skills": "HR Operations",
        "normalized_model_tags": "Recruiting; Microsoft Excel; Interviewing; Leadership; SAP; HR Operations",
        "correct_tags": "Recruiting; Microsoft Excel; Interviewing; HR Operations",
        "wrong_tags": "Leadership; SAP",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "Required: Recruiting, Interviewing and Microsoft Excel." '
            'Optional: "HR Operations is a plus, not a must." (correctly predicted). '
            'Wrong: "Leadership" (unsupported and outside taxonomy) and "SAP" (not mentioned in JD text).'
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


def build_batch_04(jobs_df: pd.DataFrame, column_order: list[str]) -> pd.DataFrame:
    """Filter source JDs to JD031-JD040 and populate annotations in exact column order."""
    batch_df = jobs_df[jobs_df["jd_id"].isin(BATCH_04_IDS)].copy().reset_index(drop=True)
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
        if jid not in BATCH_04_ANNOTATIONS:
            raise ValueError(f"Missing annotation entry for {jid}")
        for col, val in BATCH_04_ANNOTATIONS[jid].items():
            batch_df.at[idx, col] = val

    return batch_df[column_order]


def verify_batch_04(
    batch_df: pd.DataFrame, jobs_df: pd.DataFrame, approved_skills: set[str]
) -> None:
    """Verify all Batch 4 quality and consistency rules."""
    assert len(batch_df) == 10, f"Expected 10 rows, got {len(batch_df)}"
    assert batch_df["jd_id"].tolist() == BATCH_04_IDS, "JD031-JD040 order or ID mismatch."

    expected_source = jobs_df[jobs_df["jd_id"].isin(BATCH_04_IDS)].reset_index(drop=True)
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

    print("All quality verification checks passed for JD031-JD040.")


def main() -> None:
    """Create and verify data/annotated/batches/batch_04.csv."""
    project_root = Path(__file__).resolve().parent.parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    batch1_path = project_root / "data" / "annotated" / "batches" / "batch_01.csv"
    output_path = project_root / "data" / "annotated" / "batches" / "batch_04.csv"

    try:
        approved_skills, jobs_df, column_order = load_inputs(skills_path, jobs_path, batch1_path)
        batch4_df = build_batch_04(jobs_df, column_order)
        verify_batch_04(batch4_df, jobs_df, approved_skills)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        batch4_df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported Batch 4 annotations to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
