"""Ground-truth annotation and verification script for Batch 3 (JD021-JD030).

Reads the approved taxonomy, original tagged job descriptions, and Batch 1
column schema, populates manual evidence-based annotations for JD021 through JD030
following reports/evaluation_methodology.md, runs quality verification checks, and
exports data/annotated/batches/batch_03.csv without modifying any source or prior files.
"""

from pathlib import Path
import pandas as pd


BATCH_03_IDS = [f"JD{i:03d}" for i in range(21, 31)]

# Manual, evidence-based annotations for JD021-JD030 (prepared for human review)
BATCH_03_ANNOTATIONS = {
    "JD021": {
        "required_skills": "SQL; Tableau; Data Cleaning; Statistics",
        "optional_skills": "Python",
        "normalized_model_tags": "Tableau; Data Cleaning; SQL; Statistics",
        "correct_tags": "Tableau; Data Cleaning; SQL; Statistics",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "Python",
        "evidence_notes": (
            'Required: "Required: SQL, Tableau, Data Cleaning and Statistics." '
            'Optional: "Nice to have: Python." '
            'Missing: Python (optional).'
        ),
    },
    "JD022": {
        "required_skills": "TypeScript; CSS; React; HTML; JavaScript",
        "optional_skills": "Git",
        "normalized_model_tags": "Git; React; CSS; TypeScript; JavaScript",
        "correct_tags": "Git; React; CSS; TypeScript; JavaScript",
        "wrong_tags": "",
        "missing_required_skills": "HTML",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "We need someone who knows TypeScript, CSS, React, HTML and JavaScript." '
            'Optional: "Git is a plus, not a must." (correctly predicted). '
            'Normalization: "JS" -> "JavaScript" directly supported by "JavaScript" in text. '
            'Missing: HTML (required).'
        ),
    },
    "JD023": {
        "required_skills": "Python; Docker; Node.js; REST APIs",
        "optional_skills": "PostgreSQL",
        "normalized_model_tags": "Node.js; Docker; REST APIs; Python; PostgreSQL; Communication",
        "correct_tags": "Node.js; Docker; REST APIs; Python; PostgreSQL",
        "wrong_tags": "Communication",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "We need someone who knows Python, Docker, Node.js and REST APIs." '
            'Optional: "Bonus if you have used PostgreSQL." (correctly predicted). '
            'Normalization: "Node" -> "Node.js" and "API" -> "REST APIs" both directly supported '
            'by "Node.js and REST APIs" in text. '
            'Wrong: "Communication" is outside approved taxonomy despite boilerplate "Good communication matters in this team."'
        ),
    },
    "JD024": {
        "required_skills": "WordPress; Copy Editing; SEO",
        "optional_skills": "Research",
        "normalized_model_tags": "WordPress; Copy Editing; SEO",
        "correct_tags": "WordPress; Copy Editing; SEO",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "Research",
        "evidence_notes": (
            'Required: "We need someone who knows WordPress, Copy Editing and SEO." '
            'Optional: "Research is a plus, not a must." '
            'Missing: Research (optional).'
        ),
    },
    "JD025": {
        "required_skills": "Canva; Google Analytics; Email Marketing",
        "optional_skills": "Social Media Marketing",
        "normalized_model_tags": "Email Marketing; Leadership; Google Analytics; Kubernetes; Canva",
        "correct_tags": "Email Marketing; Google Analytics; Canva",
        "wrong_tags": "Leadership; Kubernetes",
        "missing_required_skills": "",
        "missing_optional_skills": "Social Media Marketing",
        "evidence_notes": (
            'Required: "We need someone who knows Canva, Google Analytics and Email Marketing." '
            'Optional: "Social Media Marketing is a plus, not a must." '
            'Wrong: "Leadership" (unsupported and outside taxonomy) and "Kubernetes" (not mentioned in JD text). '
            'Missing: Social Media Marketing (optional).'
        ),
    },
    "JD026": {
        "required_skills": "Wireframing; Design Systems; Figma",
        "optional_skills": "Prototyping",
        "normalized_model_tags": "Leadership; Design Systems; Wireframing; Figma",
        "correct_tags": "Design Systems; Wireframing; Figma",
        "wrong_tags": "Leadership",
        "missing_required_skills": "",
        "missing_optional_skills": "Prototyping",
        "evidence_notes": (
            'Required: "We need someone who knows Wireframing, Design Systems and Figma." '
            'Optional: "Prototyping is a plus, not a must." '
            'Wrong: "Leadership" is unsupported and outside approved taxonomy. '
            'Missing: Prototyping (optional).'
        ),
    },
    "JD027": {
        "required_skills": "GST; Accounting; Tally; Financial Modelling",
        "optional_skills": "Microsoft Excel",
        "normalized_model_tags": "Problem Solving; Tally; Financial Modelling",
        "correct_tags": "Tally; Financial Modelling",
        "wrong_tags": "Problem Solving",
        "missing_required_skills": "GST; Accounting",
        "missing_optional_skills": "Microsoft Excel",
        "evidence_notes": (
            'Required: "You will use GST, Accounting, Tally and Financial Modelling every day." '
            'Optional: "Nice to have: Microsoft Excel." '
            'Normalization: "Financial Modeling" -> "Financial Modelling" (US/UK spelling supported by text). '
            'Wrong: "Problem Solving" is unsupported and outside taxonomy. '
            'Missing: GST, Accounting (required) and Microsoft Excel (optional).'
        ),
    },
    "JD028": {
        "required_skills": "Machine Learning; Pandas; PyTorch",
        "optional_skills": "Python",
        "normalized_model_tags": "Pandas; Python; PyTorch",
        "correct_tags": "Pandas; Python; PyTorch",
        "wrong_tags": "",
        "missing_required_skills": "Machine Learning",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You will use Machine Learning, Pandas and PyTorch every day." '
            'Optional: "Bonus if you have used Python." (correctly predicted). '
            'Missing: Machine Learning (required).'
        ),
    },
    "JD029": {
        "required_skills": "Microsoft Excel; Written English; Zendesk",
        "optional_skills": "Customer Support",
        "normalized_model_tags": "Microsoft Excel; Written English; Customer Support",
        "correct_tags": "Microsoft Excel; Written English; Customer Support",
        "wrong_tags": "",
        "missing_required_skills": "Zendesk",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "You must be comfortable with Microsoft Excel, Written English and Zendesk." '
            'Optional: "Nice to have: Customer Support." (correctly predicted; classified optional per text despite job title). '
            'Missing: Zendesk (required).'
        ),
    },
    "JD030": {
        "required_skills": "Microsoft Excel; HR Operations; Recruiting",
        "optional_skills": "Interviewing",
        "normalized_model_tags": "Microsoft Excel; Recruiting; HR Operations; Blockchain; Leadership",
        "correct_tags": "Microsoft Excel; Recruiting; HR Operations",
        "wrong_tags": "Blockchain; Leadership",
        "missing_required_skills": "",
        "missing_optional_skills": "Interviewing",
        "evidence_notes": (
            'Required: "Required: Microsoft Excel, HR Operations and Recruiting." '
            'Optional: "Interviewing is a plus, not a must." '
            'Normalization: "Excel" -> "Microsoft Excel" directly supported by text. '
            'Wrong: "Blockchain" (not mentioned in JD text) and "Leadership" (unsupported and outside taxonomy). '
            'Missing: Interviewing (optional).'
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
    """Load approved skills, source job descriptions, and column schema from Batch 1."""
    for file_path in (skills_path, jobs_path, batch1_path):
        if not file_path.exists():
            raise FileNotFoundError(f"Required input file not found: {file_path}")

    skills_df = pd.read_csv(skills_path)
    jobs_df = pd.read_csv(jobs_path, keep_default_na=False)
    batch1_df = pd.read_csv(batch1_path, keep_default_na=False)

    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())
    column_order = batch1_df.columns.tolist()
    return approved_skills, jobs_df, column_order


def build_batch_03(jobs_df: pd.DataFrame, column_order: list[str]) -> pd.DataFrame:
    """Filter source JDs to JD021-JD030 and populate annotations in exact column order."""
    batch_df = jobs_df[jobs_df["jd_id"].isin(BATCH_03_IDS)].copy().reset_index(drop=True)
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
        if jid not in BATCH_03_ANNOTATIONS:
            raise ValueError(f"Missing annotation entry for {jid}")
        for col, val in BATCH_03_ANNOTATIONS[jid].items():
            batch_df.at[idx, col] = val

    return batch_df[column_order]


def verify_batch_03(
    batch_df: pd.DataFrame, jobs_df: pd.DataFrame, approved_skills: set[str]
) -> None:
    """Verify all Batch 3 quality and consistency rules."""
    assert len(batch_df) == 10, f"Expected 10 rows, got {len(batch_df)}"
    assert batch_df["jd_id"].tolist() == BATCH_03_IDS, "JD021-JD030 order or ID mismatch."

    expected_source = jobs_df[jobs_df["jd_id"].isin(BATCH_03_IDS)].reset_index(drop=True)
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

    print("All quality verification checks passed for JD021-JD030.")


def main() -> None:
    """Create and verify data/annotated/batches/batch_03.csv."""
    project_root = Path(__file__).resolve().parent.parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    jobs_path = project_root / "data" / "raw" / "job_descriptions.csv"
    batch1_path = project_root / "data" / "annotated" / "batches" / "batch_01.csv"
    output_path = project_root / "data" / "annotated" / "batches" / "batch_03.csv"

    try:
        approved_skills, jobs_df, column_order = load_inputs(skills_path, jobs_path, batch1_path)
        batch3_df = build_batch_03(jobs_df, column_order)
        verify_batch_03(batch3_df, jobs_df, approved_skills)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        batch3_df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported Batch 3 annotations to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
