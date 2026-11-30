# Failure Analysis and Improvement Proposal

> **Error Analysis & System Improvement Plan**  
> Grounded in validated annotations across all 50 job descriptions (`JD001`–`JD050`), comparing model outputs against [`skill_taxonomy.csv`](../data/raw/skill_taxonomy.csv) and [`evaluation_methodology.md`](evaluation_methodology.md).

---

## 1. Evaluation Overview

Across **50 job descriptions** (`200` predicted tags vs. `227` ground-truth skills: `177` required + `50` optional):

| Evaluation Mode | Averaging | `TP` | `FP` | `FN` | Precision | Recall | F1-Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Strict (Exact Match)** | Micro | 154 | 46 | 73 | 77.00% (`154/200`) | 67.84% (`154/227`) | **72.13%** |
| **Strict (Exact Match)** | Macro | 154 | 46 | 73 | 78.31% | 67.23% | **70.82%** |
| **Normalized (Synonym-Aware)** | Micro | 172 | 28 | 55 | 86.00% (`172/200`) | 75.77% (`172/227`) | **80.56%** |
| **Normalized (Synonym-Aware)** | Macro | 172 | 28 | 55 | 87.65% | 74.93% | **79.07%** |

- **Required Skill Recall (Normalized)**: **85.88%** (`152 / 177` matched; `25` missed)
- **Optional Skill Recall (Normalized)**: **40.00%** (`20 / 50` matched; `30` missed)

After controlled synonym normalization, **83 total error instances** remain: **28 False Positives** (grouped into Patterns 1 and 2 with zero double-counting) and **55 False Negatives** (Pattern 3).

---

## 2. Three Major Failure Patterns

### Pattern 1: Out-of-Taxonomy Behavioral Predictions
- **What Goes Wrong**: The model predicts general soft or behavioral skills that do not exist in the approved technical/functional skill taxonomy (`data/raw/skill_taxonomy.csv`) and lack explicit support as required technical skills (with `Communication` appearing to be triggered by generic team-culture boilerplate).
- **Error Volume**: **16 False Positives** across **16 job descriptions** (`57.14%` of all normalized `FP`s):
  - `Leadership`: 7 (`JD003`, `JD011`, `JD015`, `JD025`, `JD026`, `JD030`, `JD040`)
  - `Problem Solving`: 3 (`JD013`, `JD027`, `JD046`)
  - `Teamwork`: 3 (`JD001`, `JD019`, `JD039`)
  - `Communication`: 2 (`JD023`, `JD031`)
  - `Time Management`: 1 (`JD008`)
- **Representative Examples**:
  - **`JD003` (Backend Developer Intern)**: Predicted `Leadership` (wrong). The JD specifies `"You must be comfortable with Docker, REST APIs, PostgreSQL, Node.js and Git. Bonus if you have used Python. Good communication matters in this team."`—neither `Leadership` nor any management duty appears.
  - **`JD023` (Backend Developer Intern)**: Predicted `Communication` (wrong). Likely triggered by the standard closing sentence `"Good communication matters in this team."`, which is non-technical boilerplate excluded from `skill_taxonomy.csv`.
  - **`JD046` (UI/UX Design Intern)**: Predicted `Problem Solving` (wrong). The JD requests `"User Research, Design Systems, Figma and Prototyping"` and `"Nice to have: Wireframing"`, with zero mention of problem solving.
- **Impact on Candidate-Job Matching**: Pollutes job skill profiles with unindexed behavioral tags that candidates do not filter by and that cannot match canonical taxonomy filters, lowering matching precision (`16/200` total predictions).

---

### Pattern 2: Unsupported Approved-Skill Predictions
- **What Goes Wrong**: The model predicts skills that *do* belong to `skill_taxonomy.csv` (so a simple taxonomy filter would not catch them), yet those skills have zero supporting evidence in the job description text. Importantly, not all global occurrences of these tags are wrong—every instance must be verified against its posting text.
- **Error Volume**: **12 False Positives** across **12 job descriptions** (`42.86%` of all normalized `FP`s):
  - `SAP`: **4 wrong** (`JD004`, `JD040`, `JD044`, `JD047`), **0 correct**
  - `Kubernetes`: **3 wrong** (`JD007`, `JD012`, `JD025`), **0 correct**
  - `Blockchain`: **3 wrong** (`JD018`, `JD030`, `JD035`), **0 correct**
  - `Machine Learning`: **2 wrong** (`JD005`, `JD041`), **3 correct** (`JD018`, `JD038`, `JD048` via `ML`)
- **Representative Examples**:
  - **`JD004` (Content Writer Intern, Orbit Logistics)**: Predicted `SAP` (wrong). The text states `"We need someone who knows Content Writing, Research and WordPress. Bonus if you have used SEO."` `SAP` is never mentioned.
  - **`JD007` (Finance Intern, Lumen Cloud Systems)**: Predicted `Kubernetes` (wrong). The text states `"We need someone who knows Financial Modelling, Microsoft Excel, Accounting and GST. Bonus if you have used Tally."` `Kubernetes` is absent.
  - **`JD005` (Marketing Intern, Nimbus AI Labs)**: Predicted `Machine Learning` (wrong). The text states `"We need someone who knows Canva, Email Marketing, Copywriting and Google Analytics. Bonus if you have used Social Media Marketing."` By contrast, in **`JD018`**, `"Required: Machine Learning, Pandas, SQL and PyTorch"` explicitly supports `Machine Learning`.
  - **`JD030` (HR Intern, Kosha Fintech)**: Predicted `Blockchain` (wrong). The text states `"Required: Microsoft Excel, HR Operations and Recruiting. Interviewing is a plus, not a must."`
- **Hypothesis on Cause**: Because every unsupported `SAP` prediction occurred on Orbit Logistics postings, every unsupported `Kubernetes` on Lumen Cloud Systems, every unsupported `Blockchain` on Kosha Fintech, and every unsupported `Machine Learning` on Nimbus AI Labs, a plausible *hypothesis* is that the model uses company-name domain associations rather than strictly grounding tags in the role requirements. (This remains a hypothesis rather than a proven causal mechanism without inspecting model internals.)
- **Impact on Candidate-Job Matching**: Misleads candidates into believing unrelated technical prerequisites are needed (e.g., showing `Kubernetes` on a Finance posting or `SAP` on Content Writing), causing qualified candidates to self-screen out and generating noisy recommendations.

---

### Pattern 3: Missing Skill Extraction
- **What Goes Wrong**: The model omits approved skills explicitly stated in the job description—disproportionately dropping optional skills in less prominent trailing clauses, while also skipping required skills across both shorter and multi-item lists.
- **Error Volume**: **55 False Negatives** across **38 job descriptions**:
  - **Missing Required Skills**: **25** missed out of `177` required skills (`85.88%` recall; `14.12%` miss rate) across **20 JDs**.
    - In 3-skill required lists (`29` JDs): `16 / 87` missed (`18.4%`)
    - In 4-skill required lists (`15` JDs): `6 / 60` missed (`10.0%`)
    - In 5-skill required lists (`6` JDs): `3 / 30` missed (`10.0%`)
  - **Missing Optional Skills**: **30** missed out of `50` optional skills (`40.00%` recall; `60.00%` miss rate) across **30 JDs**.
    - `"is a plus, not a must"` phrasing: missed in **11 / 15** JDs (`73.3%`)
    - `"Bonus if you have used..."` phrasing: missed in **11 / 20** JDs (`55.0%`)
    - `"Nice to have:..."` phrasing: missed in **8 / 15** JDs (`53.3%`)
- **Representative Examples**:
  - **`JD003` (Backend Developer Intern)**: Missed required `Git` (final item in a 5-skill list: `"You must be comfortable with Docker, REST APIs, PostgreSQL, Node.js and Git."`) and missed optional `Python` (`"Bonus if you have used Python."`).
  - **`JD010` (HR Intern)**: Missed **2 of 3** required skills—`Interviewing` and `HR Operations` (`"You will use Recruiting, Interviewing and HR Operations every day."`)—plus optional `Microsoft Excel` (`"Microsoft Excel is a plus, not a must."`).
  - **`JD001` (Data Analyst Intern)**: Missed optional `Data Cleaning` (`"Data Cleaning is a plus, not a must."`) while capturing all 3 required skills.
- **Impact on Candidate-Job Matching**: Missing required skills (`25` instances) prevents postings from matching qualified candidates who search by core skills (`Power BI`, `PostgreSQL`, `Figma`, `REST APIs`). Missing optional skills (`30` instances) removes valuable differentiators (`SQL`, `Python`, `CSS`, `Git`) that help rank strong candidates higher.

---

## 3. Supporting Observation: Synonym and Naming Variations

Across the 50 postings, **18 predictions** (`9.0%` of all `200` predictions) differed from canonical taxonomy names purely in surface form across 8 controlled variants:
- `Excel` → `Microsoft Excel` (5: `JD020`, `JD030`, `JD031`, `JD047`, `JD050`)
- `Financial Modeling` → `Financial Modelling` (4: `JD007`, `JD017`, `JD027`, `JD047`)
- `Node` → `Node.js` (4: `JD003`, `JD013`, `JD023`, `JD043`)
- `API` → `REST APIs` (1: `JD023`), `JS` → `JavaScript` (1: `JD022`), `ML` → `Machine Learning` (1: `JD048`), `Postgres` → `PostgreSQL` (1: `JD033`), `Social Media` → `Social Media Marketing` (1: `JD045`).

Comparing strict vs. normalized metrics:
- **Strict Micro F1**: **72.13%** (`P = 77.00%`, `R = 67.84%`; `TP = 154, FP = 46, FN = 73`)
- **Normalized Micro F1**: **80.56%** (`P = 86.00%`, `R = 75.77%`; `TP = 172, FP = 28, FN = 55`)
- **Net Gain**: **+8.43 percentage points** in Micro F1 (`+9.00` pp Precision, `+7.93` pp Recall).

These 18 mismatches represent **surface-form alignment gaps** (abbreviations, shorthand, or US/UK spelling differences) rather than semantic tagging failures. Controlled, context-verified normalization ensures evaluation accurately measures conceptual extraction capability without double-penalizing valid tags as both `FP` and `FN`.

---

## 4. Recommended Improvement (One Integrated Approach)

*(Proposed solution — not yet implemented or experimentally evaluated.)*

### Recommendation: Evidence-Grounded, Taxonomy-Constrained Skill Extraction

Replace unconstrained tag generation with an integrated **evidence-grounded extraction pipeline** that enforces strict grounding, priority separation, and canonical alignment:

1. **Extract Skill Mentions**: Parse requirement clauses directly from the job description body while excluding company names, job titles, and generic team-culture boilerplate (e.g., *"Good communication matters in this team"*).
2. **Map to Approved Taxonomy**: Restrict output candidates strictly to the 54 canonical names in `data/raw/skill_taxonomy.csv` (via constrained decoding, structured tool/enum output, or post-generation taxonomy filtering).
3. **Validate Against Textual Evidence**: Require the model to output a verbatim supporting text snippet from the job description body for every extracted skill.
4. **Classify Required vs. Optional Slots**: Parse mandatory clauses (`Required:`, `You will use ... every day`, `We need someone who knows...`, `You must be comfortable with...`) separately from preferred/nice-to-have/bonus clauses (`Nice to have:`, `Bonus if...`, `... is a plus, not a must`).
5. **Reject Unsupported Predictions**: Deterministically discard any candidate skill whose name is outside `skill_taxonomy.csv` or whose cited evidence snippet cannot be verified in the description body.
6. **Apply Controlled Synonym Normalization**: Map known surface variants (`Excel`, `JS`, `ML`, `Financial Modeling`, `Node`, `Postgres`, `API`, `Social Media`) only when the evidence snippet supports the canonical skill.
7. **Preserve Evidence Snippets & Produce Structured Output**: Return structured predictions (`required_skills`, `optional_skills`, `evidence_snippets`) rather than flat ungrounded tag strings.

#### How This Addresses Each Observed Error Mode
- **Eliminates Out-of-Taxonomy Predictions (Pattern 1, `16 FPs`)**: Taxonomy constraint blocks non-approved soft skills (`Leadership`, `Teamwork`, `Problem Solving`, `Communication`, `Time Management`).
- **Reduces Unsupported Predictions (Pattern 2, `12 FPs`)**: Requiring a verified verbatim evidence snippet from requirement clauses (ignoring company metadata) rejects unsupported hallucinations (`SAP`, `Kubernetes`, `Blockchain`, spurious `Machine Learning`).
- **Reduces Missing Extraction & Priority Confusion (Pattern 3, `55 FNs`)**: Explicit slot-by-slot extraction across both required and optional clauses prevents dropping trailing items and distinguishes mandatory skills from nice-to-have bonuses.
- **Eliminates Surface-Form Penalties (`18 variants`)**: Canonical taxonomy output + controlled normalization ensures consistent tags without manual cleanup.

---

## 5. Proposed Testing Methodology (Not Yet Implemented)

*(Note: The proposed improvement above has NOT been implemented or tested yet. No experimental metrics exist beyond the baseline evaluation. Below is the planned validation protocol.)*

1. **Stratified Train/Dev vs. Holdout Split**:
   - Split the 50 postings into **40 development descriptions** (4 per role) and **10 holdout descriptions** (**1 posting from each of the 10 job roles**: Data Analyst, Frontend, Backend, Content Writer, Marketing, UI/UX, Finance, Machine Learning, Customer Support, HR).
   - Keep the **10 holdout JDs strictly unseen** during prompt tuning, rule refinement, and synonym table development.
2. **Controlled Comparison on the Same Holdout Set**:
   - Run both the **existing baseline model predictions** and the **proposed evidence-grounded extractor** on the identical 10 holdout JDs using the same 54-skill taxonomy (`data/raw/skill_taxonomy.csv`).
   - Score both outputs against the same human-annotated ground truth (`data/annotated/merged_annotations.csv`) and evaluation rules (`reports/evaluation_methodology.md`).
3. **Metrics & Verification Checks**:
   - Compare **Strict and Normalized Precision, Recall, and F1** (micro and macro).
   - Measure **Required-Skill Recall** and **Optional-Skill Recall** separately.
   - Compare **FP and FN counts** and verify whether **unsupported predictions** (Pattern 1 + Pattern 2 `FP`s) decrease.
   - **Manually audit** every extracted evidence snippet on the 10 holdout postings to confirm zero fabricated quotes or unsupported inferences.
4. **Known Validation Limitations**:
   - A 10-JD holdout set (1 per role) provides a small sample size for statistical significance, and the synthetic postings follow uniform template structures; broader validation on unseen real-world postings would be needed before production rollout.
