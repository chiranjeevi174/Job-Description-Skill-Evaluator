"""Ground-truth annotation and verification script for Batch 1 (JD001-JD010).

Reads the approved taxonomy and annotation template, populates manual
evidence-based annotations for JD001 through JD010 following
reports/evaluation_methodology.md, runs consistency checks, and exports
data/annotated/batches/batch_01.csv without modifying any source files.
"""

from pathlib import Path
import pandas as pd


BATCH_01_IDS = [f"JD{i:03d}" for i in range(1, 11)]

# Manual, evidence-based annotations for JD001-JD010 (prepared for human review)
BATCH_01_ANNOTATIONS = {
    "JD001": {
        "required_skills": "Python; Statistics; Microsoft Excel",
        "optional_skills": "Data Cleaning",
        "normalized_model_tags": "Statistics; Microsoft Excel; Teamwork; Python",
        "correct_tags": "Statistics; Microsoft Excel; Python",
        "wrong_tags": "Teamwork",
        "missing_required_skills": "",
        "missing_optional_skills": "Data Cleaning",
        "evidence_notes": (
            'Required: "We need someone who knows Python, Statistics and Microsoft Excel." '
            'Optional: "Data Cleaning is a plus, not a must." '
            'Wrong: "Teamwork" is not mentioned in JD text and is outside approved taxonomy.'
        ),
    },
    "JD002": {
        "required_skills": "React; TypeScript; CSS; JavaScript",
        "optional_skills": "HTML",
        "normalized_model_tags": "TypeScript; JavaScript; CSS",
        "correct_tags": "TypeScript; JavaScript; CSS",
        "wrong_tags": "",
        "missing_required_skills": "React",
        "missing_optional_skills": "HTML",
        "evidence_notes": (
            'Required: "You will use React, TypeScript, CSS and JavaScript every day." '
            'Optional: "Nice to have: HTML." '
            'Missing: React (required) and HTML (optional) were omitted by predictions.'
        ),
    },
    "JD003": {
        "required_skills": "Docker; REST APIs; PostgreSQL; Node.js; Git",
        "optional_skills": "Python",
        "normalized_model_tags": "REST APIs; PostgreSQL; Node.js; Leadership; Docker",
        "correct_tags": "REST APIs; PostgreSQL; Node.js; Docker",
        "wrong_tags": "Leadership",
        "missing_required_skills": "Git",
        "missing_optional_skills": "Python",
        "evidence_notes": (
            'Required: "You must be comfortable with Docker, REST APIs, PostgreSQL, Node.js and Git." '
            'Optional: "Bonus if you have used Python." '
            'Normalization: "Node" -> "Node.js" directly supported by "Node.js" in text. '
            'Wrong: "Leadership" is unsupported and outside approved taxonomy.'
        ),
    },
    "JD004": {
        "required_skills": "Content Writing; Research; WordPress",
        "optional_skills": "SEO",
        "normalized_model_tags": "SEO; WordPress; Research; Content Writing; SAP",
        "correct_tags": "SEO; WordPress; Research; Content Writing",
        "wrong_tags": "SAP",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "We need someone who knows Content Writing, Research and WordPress." '
            'Optional: "Bonus if you have used SEO." (correctly predicted). '
            'Wrong: "SAP" is not mentioned in the JD text.'
        ),
    },
    "JD005": {
        "required_skills": "Canva; Email Marketing; Copywriting; Google Analytics",
        "optional_skills": "Social Media Marketing",
        "normalized_model_tags": (
            "Email Marketing; Google Analytics; Canva; Copywriting; Machine Learning; Social Media Marketing"
        ),
        "correct_tags": "Email Marketing; Google Analytics; Canva; Copywriting; Social Media Marketing",
        "wrong_tags": "Machine Learning",
        "missing_required_skills": "",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "We need someone who knows Canva, Email Marketing, Copywriting and Google Analytics." '
            'Optional: "Bonus if you have used Social Media Marketing." (correctly predicted). '
            'Wrong: "Machine Learning" is not mentioned in the JD text.'
        ),
    },
    "JD006": {
        "required_skills": "Wireframing; User Research; Figma; Design Systems",
        "optional_skills": "Prototyping",
        "normalized_model_tags": "Design Systems; User Research; Wireframing; Figma",
        "correct_tags": "Design Systems; User Research; Wireframing; Figma",
        "wrong_tags": "",
        "missing_required_skills": "",
        "missing_optional_skills": "Prototyping",
        "evidence_notes": (
            'Required: "You will use Wireframing, User Research, Figma and Design Systems every day." '
            'Optional: "Nice to have: Prototyping." '
            'Missing: Prototyping (optional) was omitted by predictions.'
        ),
    },
    "JD007": {
        "required_skills": "Financial Modelling; Microsoft Excel; Accounting; GST",
        "optional_skills": "Tally",
        "normalized_model_tags": "Financial Modelling; Accounting; Microsoft Excel; GST; Kubernetes",
        "correct_tags": "Financial Modelling; Accounting; Microsoft Excel; GST",
        "wrong_tags": "Kubernetes",
        "missing_required_skills": "",
        "missing_optional_skills": "Tally",
        "evidence_notes": (
            'Required: "We need someone who knows Financial Modelling, Microsoft Excel, Accounting and GST." '
            'Optional: "Bonus if you have used Tally." '
            'Normalization: "Financial Modeling" -> "Financial Modelling" (US/UK spelling supported by text). '
            'Wrong: "Kubernetes" is not mentioned in the JD text. Missing: Tally (optional).'
        ),
    },
    "JD008": {
        "required_skills": "PyTorch; Python; SQL; Machine Learning; Statistics",
        "optional_skills": "Pandas",
        "normalized_model_tags": "Python; Statistics; SQL; Time Management; PyTorch",
        "correct_tags": "Python; Statistics; SQL; PyTorch",
        "wrong_tags": "Time Management",
        "missing_required_skills": "Machine Learning",
        "missing_optional_skills": "Pandas",
        "evidence_notes": (
            'Required: "You will use PyTorch, Python, SQL, Machine Learning and Statistics every day." '
            'Optional: "Bonus if you have used Pandas." '
            'Wrong: "Time Management" is unsupported and outside approved taxonomy. '
            'Missing: Machine Learning (required) and Pandas (optional).'
        ),
    },
    "JD009": {
        "required_skills": "Customer Support; Microsoft Excel; Written English",
        "optional_skills": "Zendesk",
        "normalized_model_tags": "Zendesk; Customer Support; Written English",
        "correct_tags": "Zendesk; Customer Support; Written English",
        "wrong_tags": "",
        "missing_required_skills": "Microsoft Excel",
        "missing_optional_skills": "",
        "evidence_notes": (
            'Required: "We need someone who knows Customer Support, Microsoft Excel and Written English." '
            'Optional: "Bonus if you have used Zendesk." (correctly predicted). '
            'Missing: Microsoft Excel (required).'
        ),
    },
    "JD010": {
        "required_skills": "Recruiting; Interviewing; HR Operations",
        "optional_skills": "Microsoft Excel",
        "normalized_model_tags": "Recruiting",
        "correct_tags": "Recruiting",
        "wrong_tags": "",
        "missing_required_skills": "Interviewing; HR Operations",
        "missing_optional_skills": "Microsoft Excel",
        "evidence_notes": (
            'Required: "You will use Recruiting, Interviewing and HR Operations every day." '
            'Optional: "Microsoft Excel is a plus, not a must." '
            'Missing: Interviewing, HR Operations (required) and Microsoft Excel (optional).'
        ),
    },
}


def split_skills(cell_value: str) -> list[str]:
    """Split a semicolon-separated skill string into a clean list."""
    if not cell_value or not isinstance(cell_value, str):
        return []
    return [item.strip() for item in cell_value.split(";") if item.strip()]


def load_inputs(skills_path: Path, template_path: Path) -> tuple[set[str], pd.DataFrame]:
    """Load approved skills set and the annotation template DataFrame."""
    if not skills_path.exists():
        raise FileNotFoundError(f"Approved skills file not found: {skills_path}")
    if not template_path.exists():
        raise FileNotFoundError(f"Annotation template not found: {template_path}")

    skills_df = pd.read_csv(skills_path)
    template_df = pd.read_csv(template_path, keep_default_na=False)

    approved_skills = set(skills_df["skill"].dropna().astype(str).str.strip())
    return approved_skills, template_df


def build_batch_01(template_df: pd.DataFrame) -> pd.DataFrame:
    """Filter template to JD001-JD010 and apply manual annotations."""
    batch_df = template_df[template_df["jd_id"].isin(BATCH_01_IDS)].copy()
    batch_df = batch_df.reset_index(drop=True)

    for idx, row in batch_df.iterrows():
        jid = row["jd_id"]
        if jid not in BATCH_01_ANNOTATIONS:
            raise ValueError(f"Missing annotation entry for {jid}")
        for col, val in BATCH_01_ANNOTATIONS[jid].items():
            batch_df.at[idx, col] = val

    return batch_df


def validate_batch(batch_df: pd.DataFrame, approved_skills: set[str]) -> None:
    """Run ground-truth annotation quality and consistency checks on Batch 1."""
    # Check 1 & 2: Exact count and IDs
    assert len(batch_df) == 10, f"Expected 10 rows, got {len(batch_df)}"
    assert batch_df["jd_id"].tolist() == BATCH_01_IDS, "JD IDs or order mismatch."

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

        # Check 3: Ground truth & correct & missing skills must be in approved taxonomy
        for label_name, skill_set in [
            ("required_skills", req),
            ("optional_skills", opt),
            ("correct_tags", corr),
            ("missing_required_skills", miss_req),
            ("missing_optional_skills", miss_opt),
        ]:
            invalid = skill_set - approved_skills
            assert not invalid, f"{jid} {label_name} has unapproved skills: {invalid}"

        # Check 5: Evidence must be populated
        assert notes, f"{jid} has empty evidence_notes."

        # Check 6: Classification consistency
        assert not (req & opt), f"{jid} has overlap between required and optional skills."
        assert corr | wrong == norm, (
            f"{jid}: correct + wrong ({corr | wrong}) must equal normalized predictions ({norm})."
        )
        assert not (corr & wrong), f"{jid} has overlap between correct and wrong tags."
        assert corr <= (req | opt), f"{jid}: correct tags {corr} not all in ground truth {req | opt}."
        assert miss_req == (req - norm), f"{jid}: missing_required_skills mismatch."
        assert miss_opt == (opt - norm), f"{jid}: missing_optional_skills mismatch."

    print("All quality and consistency checks passed for JD001-JD010.")


def main() -> None:
    """Create and verify data/annotated/batches/batch_01.csv."""
    project_root = Path(__file__).resolve().parent.parent.parent
    skills_path = project_root / "data" / "raw" / "skill_taxonomy.csv"
    template_path = project_root / "data" / "annotated" / "annotation_template.csv"
    output_path = project_root / "data" / "annotated" / "batches" / "batch_01.csv"

    try:
        approved_skills, template_df = load_inputs(skills_path, template_path)
        batch_df = build_batch_01(template_df)
        validate_batch(batch_df, approved_skills)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        batch_df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"Exported Batch 1 annotations to: {output_path}")
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
