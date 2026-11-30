# Evaluation Methodology: Job Description Skill Evaluator

> **Evaluation Methodology**  
> Standardized rules, definitions, synonym normalization policy, and metric formulas for evaluating model-generated skill tags across all 50 job descriptions.

---

## 1. Scope and Principles

This evaluation compares model-generated skill tags (`model_tags`) against the ground-truth skills explicitly requested in each job description (`description`), anchored strictly to the **approved skill taxonomy** defined in `data/raw/skill_taxonomy.csv`.

Key principles:
1. **Taxonomy-Grounded**: Only skills present in `data/raw/skill_taxonomy.csv` are eligible as valid ground-truth skills or correct predictions.
2. **Evidence-Based**: Ground-truth skills (and missing skills) must be explicitly supported by text in the individual job description. Never assume an approved skill is missing just because the model rarely or never predicted it.
3. **Traceability**: Both the original predicted tags (`original_model_tags`) and their context-validated normalized forms (`normalized_model_tags`) are preserved side-by-side.
4. **No Automated Guessing**: Fuzzy matching must never be used to automatically classify ambiguous tags. Every normalization or classification requiring context is verified manually against the job description.

---

## 2. Evaluation Definitions

### A. Correct Tags (True Positives, `TP`)
A predicted tag is **correct** if:
- After applying the controlled synonym mapping (Section 4), it matches an approved skill in `data/raw/skill_taxonomy.csv`, **AND**
- That approved skill is explicitly supported as either a required or optional skill in the job description text.

### B. Wrong Tags (False Positives, `FP`)
A predicted tag is **wrong** if any of the following apply:
1. **Unsupported by Description**: The skill does not appear in the job description text (e.g., hallucinated or inferred from company domain rather than job text).
2. **Unrelated Skill**: The tag represents an approved skill that is irrelevant or not requested in that specific posting.
3. **Outside Approved Taxonomy**: The tag does not appear in `data/raw/skill_taxonomy.csv` and has no valid entry in the controlled synonym mapping (for example, behavioral/soft skills or unapproved tools).

### C. Missing Skills (False Negatives, `FN`)
An approved skill from `data/raw/skill_taxonomy.csv` that is **explicitly mentioned** in the job description (either as required or optional) but is **absent** from the model's predicted tags (even after controlled normalization).

Missing skills are tracked separately by priority:
- `missing_required_skills`: Required approved skills omitted by the model.
- `missing_optional_skills`: Optional approved skills omitted by the model.

---

## 3. Required vs. Optional Skill Classification

Job descriptions consistently distinguish mandatory skills from preferred, nice-to-have, or bonus skills. Annotators must label them in separate columns:

| Classification | Column Name | Linguistic Cues in Job Descriptions |
| :--- | :--- | :--- |
| **Required Skills** | `required_skills` | Skills described as mandatory, essential, or part of core daily work:<br>- `"Required: ..."`<br>- `"We need someone who knows ..."`<br>- `"You must be comfortable with ..."`<br>- `"You will use ... every day."` |
| **Optional Skills** | `optional_skills` | Skills described as preferred, non-mandatory, or supplementary:<br>- `"Nice to have: ..."`<br>- `"Bonus if you have used ..."`<br>- `"... is a plus, not a must."` |

> **Optional Skill Accounting Rule**: An omitted optional skill is **never** labeled as a missing required skill (`missing_required_skills`); it is tracked separately in `missing_optional_skills`. Because overall extraction evaluation measures recall across all explicitly requested taxonomy skills (`required_skills ∪ optional_skills`), omitted optional skills still count toward overall `FN` while **Required Skill Recall** and **Optional Skill Recall** are reported separately.

---

## 4. Controlled Synonym Normalization Policy

Preliminary Dataset Inspection identified 8 naming, abbreviation, and spelling variants among model predictions. These are normalized strictly according to the controlled mapping below—**never via automated fuzzy matching**.

### Controlled Mapping Table

| Original Model Tag | Canonical Approved Skill | Context Requirement |
| :--- | :--- | :--- |
| `Excel` | `Microsoft Excel` | Direct shorthand (verify `Microsoft Excel` is supported in JD). |
| `JS` | `JavaScript` | Standard abbreviation (verify `JavaScript` is supported in JD). |
| `ML` | `Machine Learning` | Standard acronym (verify `Machine Learning` is supported in JD). |
| `Financial Modeling` | `Financial Modelling` | US vs. UK spelling variation (verify `Financial Modelling` is supported in JD). |
| `Postgres` | `PostgreSQL` | Direct shorthand (verify `PostgreSQL` is supported in JD). |
| `API` | `REST APIs` | **Context-dependent**: Map to `REST APIs` *only* when REST APIs are explicitly supported by the job description. |
| `Node` | `Node.js` | **Context-dependent**: Map to `Node.js` *only* when `Node.js` is explicitly supported by the job description. |
| `Social Media` | `Social Media Marketing` | **Context-dependent**: Map to `Social Media Marketing` *only* when marketing context / `Social Media Marketing` is explicitly supported by the description. |

### Normalization Rules
1. Always preserve the raw tag string in `original_model_tags`.
2. Record the standardized tag list in `normalized_model_tags` only after validating JD context for context-dependent mappings (`API`, `Node`, `Social Media`).
3. If a context-dependent tag appears in a JD that does *not* support the mapped approved skill, do not force-map it; leave it unmapped or mark it in `wrong_tags` and document the reason in `evidence_notes`.

---

## 5. Handling Ambiguous and Edge Cases

1. **Behavioral / Soft Skills Outside Taxonomy**  
   - *Examples*: `Communication`, `Leadership`, `Teamwork`, `Problem Solving`, `Time Management`.
   - *Context*: Job descriptions often contain boilerplate such as *"Good communication matters in this team."*
   - *Rule*: Because the evaluation taxonomy (`data/raw/skill_taxonomy.csv`) contains technical, functional, and domain skills—and excludes these soft skills—any predicted soft skill outside the taxonomy is classified under **`wrong_tags`**.

2. **Context-Dependent Shorthand Without Supporting Evidence**  
   - If the model predicts `API` in a description that mentions general software concepts but never mentions `REST APIs`, `API` is **not** mapped to `REST APIs` and is classified as **`wrong_tags`**.

3. **Approved Skills Never Predicted Globally**  
   - Dataset Inspection showed 6 approved skills (`AWS`, `C++`, `Java`, `Jira`, `Looker`, `R`) did not appear in any model predictions.
   - *Rule*: Do not automatically label these as missing. Only record them in `missing_required_skills` or `missing_optional_skills` if they explicitly appear in a specific job description.

4. **Duplicate Semantic Tags in One Posting**  
   - If normalization causes a model prediction to duplicate an already-present approved skill within the same JD, count the canonical skill only once toward True Positives and note the redundancy in `evidence_notes`.

5. **Non-Approved Domain Tools in Text**  
   - If a JD text mentions a non-taxonomy tool or trait not present in `data/raw/skill_taxonomy.csv`, do not add it to `required_skills` or `optional_skills` for the main taxonomy-grounded evaluation; optionally note it in `evidence_notes` if relevant to model behavior.

---

## 6. Annotation Schema (`data/annotated/annotation_template.csv`)

Each of the 50 job descriptions is represented by one row with semicolon-separated (`; `) skill lists:

| Column | Description |
| :--- | :--- |
| `jd_id` | Unique job identifier (`JD001`–`JD050`). |
| `title` | Job role title from the source dataset. |
| `company` | Company name from the source dataset. |
| `description` | Full original job description text for direct ground-truth verification. |
| `required_skills` | Ground-truth required skills from `data/raw/skill_taxonomy.csv` (`; `-delimited). |
| `optional_skills` | Ground-truth optional skills from `data/raw/skill_taxonomy.csv` (`; `-delimited). |
| `original_model_tags` | Exact raw `model_tags` preserved from `data/raw/job_descriptions.csv`. |
| `normalized_model_tags` | Context-verified normalized tags using Section 4 mapping (`; `-delimited). |
| `correct_tags` | Predicted tags verified as True Positives (`; `-delimited). |
| `wrong_tags` | Predicted tags verified as False Positives (`; `-delimited). |
| `missing_required_skills` | Required ground-truth skills absent from predictions (`; `-delimited). |
| `missing_optional_skills` | Optional ground-truth skills absent from predictions (`; `-delimited). |
| `evidence_notes` | Concise justification for edge cases, context mappings, or errors. |

---

## 7. Precision, Recall, and F1 Calculation Methodology

Once manual Ground-Truth Annotation is completed, quantitative metrics are computed as follows:

### Core Counts (Per Job Description $i$)
- $\text{TP}_i = |\text{correct\_tags}_i|$
- $\text{FP}_i = |\text{wrong\_tags}_i|$
- $\text{FN}_i = |\text{missing\_required\_skills}_i| + |\text{missing\_optional\_skills}_i|$

### Per-Job & Macro-Averaged Metrics
For each job description $i$:
$$\text{Precision}_i = \frac{\text{TP}_i}{\text{TP}_i + \text{FP}_i} \quad (\text{0 if } \text{TP}_i + \text{FP}_i = 0)$$
$$\text{Recall}_i = \frac{\text{TP}_i}{\text{TP}_i + \text{FN}_i} \quad (\text{0 if } \text{TP}_i + \text{FN}_i = 0)$$
$$\text{F1}_i = \frac{2 \cdot \text{Precision}_i \cdot \text{Recall}_i}{\text{Precision}_i + \text{Recall}_i} \quad (\text{0 if } \text{Precision}_i + \text{Recall}_i = 0)$$

- **Macro-Average**: Arithmetic mean of $\text{Precision}_i$, $\text{Recall}_i$, and $\text{F1}_i$ across all $N = 50$ job descriptions (weights each job equally).

### Micro-Averaged Metrics (Dataset-Wide)
Pool all counts across all $N = 50$ job descriptions:
$$\text{TP}_{\text{total}} = \sum_{i=1}^{N} \text{TP}_i, \quad \text{FP}_{\text{total}} = \sum_{i=1}^{N} \text{FP}_i, \quad \text{FN}_{\text{total}} = \sum_{i=1}^{N} \text{FN}_i$$
$$\text{Micro Precision} = \frac{\text{TP}_{\text{total}}}{\text{TP}_{\text{total}} + \text{FP}_{\text{total}}}, \quad \text{Micro Recall} = \frac{\text{TP}_{\text{total}}}{\text{TP}_{\text{total}} + \text{FN}_{\text{total}}}$$
$$\text{Micro F1} = \frac{2 \cdot \text{Micro Precision} \cdot \text{Micro Recall}}{\text{Micro Precision} + \text{Micro Recall}}$$

### Supplementary Evaluation Views
To surface nuance beyond a single F1 score, Metric Evaluation reporting breaks down:
1. **Strict Exact-Match vs. Normalized Evaluation**: Comparing performance before and after controlled synonym normalization to quantify formatting/naming penalties.
2. **Required-Skill Recall vs. Optional-Skill Recall**: Measuring how reliably the model captures mandatory skills compared to nice-to-have skills:
   $$\text{Recall}_{\text{required}} = \frac{\text{TP}_{\text{required}}}{\text{TP}_{\text{required}} + \text{FN}_{\text{required}}}, \quad \text{Recall}_{\text{optional}} = \frac{\text{TP}_{\text{optional}}}{\text{TP}_{\text{optional}} + \text{FN}_{\text{optional}}}$$
3. **Error Taxonomy Breakdown**: Grouping False Positives into (a) unsupported hallucinations, (b) non-taxonomy behavioral skills, and (c) unmapped variants.
