# Job Description Skill Tagging Evaluation

## 1. Evaluation Method
We evaluated an existing skill-tagging model across **50 job descriptions** (`JD001`–`JD050`) against a **54-skill approved taxonomy** and **227** explicitly supported ground-truth skills (**177** required + **50** optional). Predictions were scored without training or modifying the underlying model:
- **True Positive (`TP`)**: Predicted tag matches an approved taxonomy skill explicitly supported in the posting text.
- **False Positive (`FP`)**: Predicted tag is absent from the taxonomy, unsupported by the posting text, or inferred without textual evidence.
- **False Negative (`FN`)**: Approved skill explicitly mentioned in the posting (required or optional) that is absent from predictions.
- **Controlled Synonym Normalization**: Eight surface variants (`Excel` → `Microsoft Excel`, `JS` → `JavaScript`, `ML` → `Machine Learning`, `Financial Modeling` → `Financial Modelling`, `Postgres` → `PostgreSQL`, and context-verified `Node` → `Node.js`, `API` → `REST APIs`, `Social Media` → `Social Media Marketing`) were normalized after verifying posting text—never via fuzzy matching—while keeping raw tags for strict comparison.
- **Optional Skills**: Preferred/nice-to-have/bonus skills were labeled separately from mandatory skills. Omitted optional skills are not counted as missing required skills, but count toward overall `FN` with Required and Optional recall reported separately.

## 2. Results
Metrics below are **micro-averaged** (pooled counts across all 50 job descriptions and 200 predicted tags):

| Evaluation Mode | TP | FP | FN | Precision | Recall | Micro F1 |
|---|---:|---:|---:|---:|---:|---:|
| **Strict (Exact Match)** | 154 | 46 | 73 | 77.00% (`154/200`) | 67.84% (`154/227`) | 72.13% |
| **Normalized (Synonym-Aware)** | **172** | **28** | **55** | **86.00%** (`172/200`) | **75.77%** (`172/227`) | **80.56%** |

- **Required Skill Recall (Normalized)**: **85.88%** (`152/177` matched; `25` missed)
- **Optional Skill Recall (Normalized)**: **40.00%** (`20/50` matched; `30` missed)
- Normalizing 18 surface-form variants raised Micro F1 by **+8.43 percentage points** (`72.13%` → `80.56%`).

## 3. Three Failure Patterns
After normalization, **83 errors** remain (`28` FPs + `55` FNs, zero double-counting):
1. **Out-of-Taxonomy Behavioral Predictions (`16` FPs across 16 JDs)**: Soft skills absent from the taxonomy, including `Leadership` (`JD003`), `Communication` (`JD023`, triggered near team-culture boilerplate), and `Problem Solving` (`JD046`).
2. **Unsupported Approved-Skill Predictions (`12` FPs across 12 JDs)**: Valid taxonomy tags absent from posting text, including `SAP` (`JD004` Content Writer), `Kubernetes` (`JD007` Finance), and `Blockchain` (`JD030` HR). Notably, each wrong prediction aligns consistently with specific company names (a hypothesis requiring model-internal inspection).
3. **Missing Skill Extraction (`55` FNs across 38 JDs)**: `25` omitted required skills (e.g., `Git` in `JD003`; `Interviewing`, `HR Operations` in `JD010`) and `30` omitted optional skills (e.g., `Data Cleaning` in `JD001`), degrading search filtering and candidate ranking.

## 4. Recommended Fix
**Evidence-Grounded, Taxonomy-Constrained Skill Extraction** *(proposed, not yet implemented)*: Constrain outputs strictly to the 54 canonical skills, require a verbatim supporting text snippet per skill (excluding company names and generic boilerplate), extract required and optional clauses in separate slots, apply controlled synonym normalization, and deterministically reject predictions lacking text-span verification. This should be implemented first because it is designed to reduce both hallucination types (28 FPs) and optional-clause omissions (30 FNs) through taxonomy constraints, evidence verification and separate required/optional extraction.

## 5. Validation Plan
Test the proposed pipeline against the existing baseline on a role-stratified **40-development / 10-holdout** split (1 unseen posting per role) using the same 54-skill taxonomy and ground truth. Compare Strict and Normalized Precision, Recall, Micro F1, separate Required/Optional recall, FP/FN reductions, and manually audit all extracted evidence spans.
