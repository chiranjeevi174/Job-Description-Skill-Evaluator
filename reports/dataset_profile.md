# Dataset Profile: Job Description Skill Evaluator

> **Dataset Inspection**  
> Comprehensive inspection, validation, and exploratory data quality analysis.

---

## 1. Executive Dataset Summary

| Metric | Approved Skill Taxonomy | Job Descriptions Dataset |
| :--- | :--- | :--- |
| **File Path** | `data/raw/skill_taxonomy.csv` | `data/raw/job_descriptions.csv` |
| **Total Records** | 54 | 50 |
| **Total Columns** | 1 (`skill`) | 5 |
| **Primary Identifiers** | Skill name | `jd_id` (`JD001` to `JD050`) |
| **Missing / Null Values** | 0 | 0 across all columns |
| **Duplicate Records** | 0 | 0 duplicate IDs |
| **Unique Entities** | 54 approved skills | 61 unique predicted tags |
| **Total Tag Predictions** | N/A | 200 tag instances across 50 JDs |

## 2. Approved Skill Taxonomy Inspection (`data/raw/skill_taxonomy.csv`)

- **Total Approved Skills**: 54
- **Missing / Null Count**: 0
- **Empty String Count**: 0
- **Duplicate Skills Count**: 0
- **Whitespace Artifacts**: 0

### Full Approved Skills Taxonomy (Alphabetical)

| Index | Approved Skill Name | Present in Predictions? |
| :---: | :--- | :---: |
| 1 | AWS | **No (Unpredicted)** |
| 2 | Accounting | Yes |
| 3 | Blockchain | Yes |
| 4 | C++ | **No (Unpredicted)** |
| 5 | CSS | Yes |
| 6 | Canva | Yes |
| 7 | Content Writing | Yes |
| 8 | Copy Editing | Yes |
| 9 | Copywriting | Yes |
| 10 | Customer Support | Yes |
| 11 | Data Cleaning | Yes |
| 12 | Design Systems | Yes |
| 13 | Docker | Yes |
| 14 | Email Marketing | Yes |
| 15 | Figma | Yes |
| 16 | Financial Modelling | Yes |
| 17 | GST | Yes |
| 18 | Git | Yes |
| 19 | Google Analytics | Yes |
| 20 | HR Operations | Yes |
| 21 | HTML | Yes |
| 22 | Interviewing | Yes |
| 23 | Java | **No (Unpredicted)** |
| 24 | JavaScript | Yes |
| 25 | Jira | **No (Unpredicted)** |
| 26 | Kubernetes | Yes |
| 27 | Looker | **No (Unpredicted)** |
| 28 | Machine Learning | Yes |
| 29 | Microsoft Excel | Yes |
| 30 | Node.js | Yes |
| 31 | Pandas | Yes |
| 32 | PostgreSQL | Yes |
| 33 | Power BI | Yes |
| 34 | Prototyping | Yes |
| 35 | PyTorch | Yes |
| 36 | Python | Yes |
| 37 | R | **No (Unpredicted)** |
| 38 | REST APIs | Yes |
| 39 | React | Yes |
| 40 | Recruiting | Yes |
| 41 | Research | Yes |
| 42 | SAP | Yes |
| 43 | SEO | Yes |
| 44 | SQL | Yes |
| 45 | Social Media Marketing | Yes |
| 46 | Statistics | Yes |
| 47 | Tableau | Yes |
| 48 | Tally | Yes |
| 49 | TypeScript | Yes |
| 50 | User Research | Yes |
| 51 | Wireframing | Yes |
| 52 | WordPress | Yes |
| 53 | Written English | Yes |
| 54 | Zendesk | Yes |

## 3. Job Descriptions Dataset Inspection (`data/raw/job_descriptions.csv`)

- **Total Job Descriptions**: 50
- **Unique Job IDs**: 50 (`JD001` through `JD050`)
- **Duplicate Job IDs**: 0
- **Missing Titles**: 0
- **Missing Descriptions**: 0

### Schema and Data Types

| Column Name | Inferred Data Type | Null Count | Description |
| :--- | :--- | :---: | :--- |
| `jd_id` | `str` | 0 | Unique job identifier string (e.g. JD001) |
| `title` | `str` | 0 | Standardized job title for the role |
| `company` | `str` | 0 | Hiring organization name |
| `description` | `str` | 0 | Full text of the job description and requirements |
| `model_tags` | `str` | 0 | Semicolon-delimited string of predicted skill tags |

### Distribution by Job Role and Company

- **Job Titles** (10 roles, 5 job descriptions each):
  - `Backend Developer Intern`: 5 postings
  - `Content Writer Intern`: 5 postings
  - `Customer Support Intern`: 5 postings
  - `Data Analyst Intern`: 5 postings
  - `Finance Intern`: 5 postings
  - `Frontend Developer Intern`: 5 postings
  - `HR Intern`: 5 postings
  - `Machine Learning Intern`: 5 postings
  - `Marketing Intern`: 5 postings
  - `UI/UX Design Intern`: 5 postings
- **Companies** (10 organizations):
  - `Pebble Health`: 9 postings
  - `Kite Learning`: 6 postings
  - `Tarang Media`: 6 postings
  - `Kosha Fintech`: 5 postings
  - `Orbit Logistics`: 5 postings
  - `Saffron Foods`: 5 postings
  - `Vayu Mobility`: 5 postings
  - `Lumen Cloud Systems`: 4 postings
  - `Brightlane Retail`: 3 postings
  - `Nimbus AI Labs`: 2 postings

## 4. Model Tag Extraction & Distribution Analysis

- **Total Tag Occurrences (Sum across all JDs)**: 200
- **Unique Predicted Tags**: 61
- **Minimum Tags per JD**: 1
- **Maximum Tags per JD**: 7
- **Mean Tags per JD**: 4.00
- **Median Tags per JD**: 4.0

### Tags per Job Description Distribution

| Tags Count per JD | Number of JDs | Percentage of Dataset |
| :---: | :---: | :---: |
| 1 tags | 1 | 2.0% |
| 2 tags | 5 | 10.0% |
| 3 tags | 14 | 28.0% |
| 4 tags | 12 | 24.0% |
| 5 tags | 10 | 20.0% |
| 6 tags | 7 | 14.0% |
| 7 tags | 1 | 2.0% |

### Per-Job Predicted Tag Breakdown

| Job ID | Role | Company | Tag Count | Predicted Model Tags |
| :--- | :--- | :--- | :---: | :--- |
| `JD001` | Data Analyst Intern | Kite Learning | 4 | Statistics; Microsoft Excel; Teamwork; Python |
| `JD002` | Frontend Developer Intern | Orbit Logistics | 3 | TypeScript; JavaScript; CSS |
| `JD003` | Backend Developer Intern | Vayu Mobility | 5 | REST APIs; PostgreSQL; Node; Leadership; Docker |
| `JD004` | Content Writer Intern | Orbit Logistics | 5 | SEO; WordPress; Research; Content Writing; SAP |
| `JD005` | Marketing Intern | Nimbus AI Labs | 6 | Email Marketing; Google Analytics; Canva; Copywriting; Machine Learning; Social Media Marketing |
| `JD006` | UI/UX Design Intern | Kite Learning | 4 | Design Systems; User Research; Wireframing; Figma |
| `JD007` | Finance Intern | Lumen Cloud Systems | 5 | Financial Modeling; Accounting; Microsoft Excel; GST; Kubernetes |
| `JD008` | Machine Learning Intern | Tarang Media | 5 | Python; Statistics; SQL; Time Management; PyTorch |
| `JD009` | Customer Support Intern | Saffron Foods | 3 | Zendesk; Customer Support; Written English |
| `JD010` | HR Intern | Tarang Media | 1 | Recruiting |
| `JD011` | Data Analyst Intern | Vayu Mobility | 7 | SQL; Power BI; Data Cleaning; Leadership; Python; Tableau; Microsoft Excel |
| `JD012` | Frontend Developer Intern | Lumen Cloud Systems | 4 | TypeScript; Kubernetes; CSS; Git |
| `JD013` | Backend Developer Intern | Pebble Health | 3 | Problem Solving; Python; Node |
| `JD014` | Content Writer Intern | Pebble Health | 2 | Research; SEO |
| `JD015` | Marketing Intern | Saffron Foods | 4 | Email Marketing; Copywriting; Leadership; Google Analytics |
| `JD016` | UI/UX Design Intern | Saffron Foods | 2 | Prototyping; Design Systems |
| `JD017` | Finance Intern | Kosha Fintech | 3 | Tally; Accounting; Financial Modeling |
| `JD018` | Machine Learning Intern | Kosha Fintech | 5 | Pandas; SQL; Machine Learning; PyTorch; Blockchain |
| `JD019` | Customer Support Intern | Tarang Media | 3 | Microsoft Excel; Teamwork; Customer Support |
| `JD020` | HR Intern | Pebble Health | 3 | Recruiting; Interviewing; Excel |
| `JD021` | Data Analyst Intern | Brightlane Retail | 4 | Tableau; Data Cleaning; SQL; Statistics |
| `JD022` | Frontend Developer Intern | Kite Learning | 5 | Git; React; CSS; TypeScript; JS |
| `JD023` | Backend Developer Intern | Pebble Health | 6 | Node; Docker; API; Python; PostgreSQL; Communication |
| `JD024` | Content Writer Intern | Kosha Fintech | 3 | WordPress; Copy Editing; SEO |
| `JD025` | Marketing Intern | Lumen Cloud Systems | 5 | Email Marketing; Leadership; Google Analytics; Kubernetes; Canva |
| `JD026` | UI/UX Design Intern | Brightlane Retail | 4 | Leadership; Design Systems; Wireframing; Figma |
| `JD027` | Finance Intern | Tarang Media | 3 | Problem Solving; Tally; Financial Modeling |
| `JD028` | Machine Learning Intern | Lumen Cloud Systems | 3 | Pandas; Python; PyTorch |
| `JD029` | Customer Support Intern | Kite Learning | 3 | Microsoft Excel; Written English; Customer Support |
| `JD030` | HR Intern | Kosha Fintech | 5 | Excel; Recruiting; HR Operations; Blockchain; Leadership |
| `JD031` | Data Analyst Intern | Tarang Media | 5 | Data Cleaning; Python; Communication; Excel; Statistics |
| `JD032` | Frontend Developer Intern | Vayu Mobility | 4 | HTML; Git; React; JavaScript |
| `JD033` | Backend Developer Intern | Saffron Foods | 4 | Node.js; Postgres; Python; Git |
| `JD034` | Content Writer Intern | Pebble Health | 4 | WordPress; Content Writing; Research; SEO |
| `JD035` | Marketing Intern | Kosha Fintech | 6 | Google Analytics; Canva; Blockchain; Email Marketing; Social Media Marketing; Copywriting |
| `JD036` | UI/UX Design Intern | Tarang Media | 3 | Wireframing; Figma; User Research |
| `JD037` | Finance Intern | Kite Learning | 3 | Financial Modelling; Accounting; Tally |
| `JD038` | Machine Learning Intern | Pebble Health | 6 | SQL; Python; Machine Learning; Pandas; PyTorch; Statistics |
| `JD039` | Customer Support Intern | Brightlane Retail | 5 | Zendesk; Written English; Microsoft Excel; Teamwork; Customer Support |
| `JD040` | HR Intern | Orbit Logistics | 6 | Recruiting; Microsoft Excel; Interviewing; Leadership; SAP; HR Operations |
| `JD041` | Data Analyst Intern | Nimbus AI Labs | 3 | Machine Learning; Data Cleaning; Microsoft Excel |
| `JD042` | Frontend Developer Intern | Vayu Mobility | 3 | JavaScript; Git; React |
| `JD043` | Backend Developer Intern | Pebble Health | 2 | Node; Git |
| `JD044` | Content Writer Intern | Orbit Logistics | 4 | SAP; Research; Content Writing; SEO |
| `JD045` | Marketing Intern | Pebble Health | 2 | Email Marketing; Social Media |
| `JD046` | UI/UX Design Intern | Kite Learning | 4 | Wireframing; Prototyping; User Research; Problem Solving |
| `JD047` | Finance Intern | Orbit Logistics | 6 | Accounting; Excel; SAP; Tally; GST; Financial Modeling |
| `JD048` | Machine Learning Intern | Saffron Foods | 6 | PyTorch; SQL; Statistics; Python; Pandas; ML |
| `JD049` | Customer Support Intern | Pebble Health | 2 | Written English; Zendesk |
| `JD050` | HR Intern | Vayu Mobility | 4 | Interviewing; Excel; HR Operations; Recruiting |

## 5. Unique Predicted Tags Catalog

There are **61** distinct tags output across all job descriptions:

| Tag Name | Total Frequency | Exact Match in Approved List? | Preliminary Classification |
| :--- | :---: | :---: | :--- |
| `API` | 1 | **No** | Potential Variant (`REST APIs`) |
| `Accounting` | 4 | Yes | Exact Approved Skill |
| `Blockchain` | 3 | Yes | Exact Approved Skill |
| `CSS` | 3 | Yes | Exact Approved Skill |
| `Canva` | 3 | Yes | Exact Approved Skill |
| `Communication` | 2 | **No** | Unlisted / Behavioral Skill |
| `Content Writing` | 3 | Yes | Exact Approved Skill |
| `Copy Editing` | 1 | Yes | Exact Approved Skill |
| `Copywriting` | 3 | Yes | Exact Approved Skill |
| `Customer Support` | 4 | Yes | Exact Approved Skill |
| `Data Cleaning` | 4 | Yes | Exact Approved Skill |
| `Design Systems` | 3 | Yes | Exact Approved Skill |
| `Docker` | 2 | Yes | Exact Approved Skill |
| `Email Marketing` | 5 | Yes | Exact Approved Skill |
| `Excel` | 5 | **No** | Potential Variant (`Microsoft Excel`) |
| `Figma` | 3 | Yes | Exact Approved Skill |
| `Financial Modeling` | 4 | **No** | Potential Variant (`Financial Modelling`) |
| `Financial Modelling` | 1 | Yes | Exact Approved Skill |
| `GST` | 2 | Yes | Exact Approved Skill |
| `Git` | 6 | Yes | Exact Approved Skill |
| `Google Analytics` | 4 | Yes | Exact Approved Skill |
| `HR Operations` | 3 | Yes | Exact Approved Skill |
| `HTML` | 1 | Yes | Exact Approved Skill |
| `Interviewing` | 3 | Yes | Exact Approved Skill |
| `JS` | 1 | **No** | Potential Variant (`JavaScript`) |
| `JavaScript` | 3 | Yes | Exact Approved Skill |
| `Kubernetes` | 3 | Yes | Exact Approved Skill |
| `Leadership` | 7 | **No** | Unlisted / Behavioral Skill |
| `ML` | 1 | **No** | Potential Variant (`Machine Learning`) |
| `Machine Learning` | 4 | Yes | Exact Approved Skill |
| `Microsoft Excel` | 8 | Yes | Exact Approved Skill |
| `Node` | 4 | **No** | Potential Variant (`Node.js`) |
| `Node.js` | 1 | Yes | Exact Approved Skill |
| `Pandas` | 4 | Yes | Exact Approved Skill |
| `PostgreSQL` | 2 | Yes | Exact Approved Skill |
| `Postgres` | 1 | **No** | Potential Variant (`PostgreSQL`) |
| `Power BI` | 1 | Yes | Exact Approved Skill |
| `Problem Solving` | 3 | **No** | Unlisted / Behavioral Skill |
| `Prototyping` | 2 | Yes | Exact Approved Skill |
| `PyTorch` | 5 | Yes | Exact Approved Skill |
| `Python` | 10 | Yes | Exact Approved Skill |
| `REST APIs` | 1 | Yes | Exact Approved Skill |
| `React` | 3 | Yes | Exact Approved Skill |
| `Recruiting` | 5 | Yes | Exact Approved Skill |
| `Research` | 4 | Yes | Exact Approved Skill |
| `SAP` | 4 | Yes | Exact Approved Skill |
| `SEO` | 5 | Yes | Exact Approved Skill |
| `SQL` | 6 | Yes | Exact Approved Skill |
| `Social Media` | 1 | **No** | Potential Variant (`Social Media Marketing`) |
| `Social Media Marketing` | 2 | Yes | Exact Approved Skill |
| `Statistics` | 6 | Yes | Exact Approved Skill |
| `Tableau` | 2 | Yes | Exact Approved Skill |
| `Tally` | 4 | Yes | Exact Approved Skill |
| `Teamwork` | 3 | **No** | Unlisted / Behavioral Skill |
| `Time Management` | 1 | **No** | Unlisted / Behavioral Skill |
| `TypeScript` | 3 | Yes | Exact Approved Skill |
| `User Research` | 3 | Yes | Exact Approved Skill |
| `Wireframing` | 4 | Yes | Exact Approved Skill |
| `WordPress` | 3 | Yes | Exact Approved Skill |
| `Written English` | 4 | Yes | Exact Approved Skill |
| `Zendesk` | 3 | Yes | Exact Approved Skill |

## 6. Missing and Duplicate Value Analysis

### Missing Value Summary
- **`skill_taxonomy.csv`**: Zero null, NaN, or whitespace-only records detected.
- **`job_descriptions.csv`**: Zero null, NaN, or empty values across all 5 columns (`jd_id`, `title`, `company`, `description`, `model_tags`).
- **Integrity Verdict**: The raw inputs exhibit 100% completeness with no missing values requiring imputation.

### Duplicate Value Summary
- **Skill List Duplicates**: Zero duplicate skill rows detected.
- **Job Description Duplicates**: Zero duplicate job rows or duplicate `jd_id` values.
- **Internal Tag Duplicates**: No job description contains duplicate tag strings within its own `model_tags` semicolon list.

## 7. Data Quality Analysis: Non-Exact Matches & Naming Variations

> **Note on Methodology**: During dataset inspection, non-exact matches are NOT marked as errors or incorrect tags. These are preliminary data quality observations highlighting vocabulary divergence, spelling variants, abbreviations, and non-taxonomy terms.

### 7.1 Potential Synonym / Naming Variations (8 identified)

| Predicted Tag | Frequency | Candidate Approved Skill | Variation Type | Associated Job IDs |
| :--- | :---: | :--- | :--- | :--- |
| `API` | 1 | `REST APIs` | Component / Sub-concept | `JD023` |
| `Excel` | 5 | `Microsoft Excel` | Shorthand / Brand omission | `JD020`, `JD030`, `JD031`, `JD047`, `JD050` |
| `Financial Modeling` | 4 | `Financial Modelling` | US vs UK spelling | `JD007`, `JD017`, `JD027`, `JD047` |
| `JS` | 1 | `JavaScript` | Common abbreviation | `JD022` |
| `ML` | 1 | `Machine Learning` | Standard acronym | `JD048` |
| `Node` | 4 | `Node.js` | Colloquial abbreviation | `JD003`, `JD013`, `JD023`, `JD043` |
| `Postgres` | 1 | `PostgreSQL` | Colloquial abbreviation | `JD033` |
| `Social Media` | 1 | `Social Media Marketing` | Partial phrase / Truncation | `JD045` |

### 7.2 Behavioral / Soft Skills Outside Technical Taxonomy (5 identified)

Several job descriptions include general behavioral phrases such as *'Good communication matters in this team.'* The tagging model frequently extracted these as skill tags, even though the approved skill taxonomy focuses strictly on technical, functional, and domain tools.

| Predicted Tag | Frequency | Nature of Tag | Sample Occurring Job IDs |
| :--- | :---: | :--- | :--- |
| `Communication` | 2 | Behavioral / Soft Skill (Not in technical skill taxonomy) | `JD023`, `JD031` |
| `Leadership` | 7 | Behavioral / Soft Skill (Not in technical skill taxonomy) | `JD003`, `JD011`, `JD015`, `JD025`, `JD026`, `JD030`, `JD040` |
| `Problem Solving` | 3 | Behavioral / Soft Skill (Not in technical skill taxonomy) | `JD013`, `JD027`, `JD046` |
| `Teamwork` | 3 | Behavioral / Soft Skill (Not in technical skill taxonomy) | `JD001`, `JD019`, `JD039` |
| `Time Management` | 1 | Behavioral / Soft Skill (Not in technical skill taxonomy) | `JD008` |

### 7.3 Approved Skills Never Predicted by the Model (6 skills)

The following **6 skills** from `data/raw/skill_taxonomy.csv` were never predicted for any job description:

- `AWS`
- `C++`
- `Java`
- `Jira`
- `Looker`
- `R`

## 8. Initial Data Quality Observations & Evaluation Methodology Recommendations

1. **High Structural Quality**: The input CSV files have zero missing entries, zero duplicate identifiers, and valid formatting.
2. **Taxonomy Alignment Gap**: Out of 61 unique predicted tags, **48 (78.7%)** exactly match approved skill names, while **13 (21.3%)** deviate.
3. **Spelling and Localization Discrepancies**: British vs American spelling (`Financial Modelling` vs `Financial Modeling`) accounts for 4 non-exact occurrences.
4. **Abbreviation & Shorthand Leakage**: Industry abbreviations (`Node`, `JS`, `Postgres`, `ML`, `API`, `Excel`) reflect standard informal developer parlance rather than official canonical names.
5. **Behavioral Skill Extraction**: Generic job description boilerplates triggered model extraction of soft skills (`Leadership`, `Teamwork`, `Communication`, `Problem Solving`, `Time Management`).
6. **Next Steps for Evaluation Methodology**: An evaluation framework must formally define matching policies (strict exact match vs normalized/synonym-aware match) and establish ground-truth annotations before any quantitative scoring (Precision, Recall, F1) is computed.
