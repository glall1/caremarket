# CareMarket

*Healthcare Market Intelligence for South Florida*

**Key finding:** Of the 12 current dental shortage designation records matching Broward, 9 (75%) are Proposed For Withdrawal and 3 are Designated. The average HPSA score is 17.8 and the highest is 25, making designation status an important part of a consultant’s preliminary market research. These results are not pediatric-specific and cannot establish paying demand.

![CareMarket dashboard displaying Broward dental results: 12 designations, 1 county, average score 17.8 and highest score 25](docs/broward-dental-dashboard.png)

## The Plan

### 1. Who is your intended user?

My intended users are small business consultants and healthcare
entrepreneurs who are considering opening or advising a healthcare
business in South Florida, specifically Miami-Dade, Broward, and
Palm Beach counties.

A typical user wants to understand where healthcare services are
lacking, assess local economic conditions, and compare potential
business opportunities across the three counties.

My external tester will be a former colleague from the Florida
SBDC at FIU, who advises small business clients on similar decisions.

### 2. What does the user choose or type, and what do they see?

The user types a healthcare business idea in plain language,
such as "I want to open a pediatric dental clinic in Broward."

Users can also manually select:

- County: Miami-Dade, Broward, Palm Beach, or all three.
- Healthcare type: Primary Care, Dental, or Mental Health.
- Designation type.
- Minimum healthcare shortage score.
- Designation status: Current, Historical, or All.

The application then displays:

- A table of matching HRSA healthcare shortage designations,
  including their shortage scores, designation types, and counties.
- An interactive chart comparing healthcare shortage scores across
  the selected counties for one healthcare type at a time.
- A separate panel of economic indicators for each selected county,
  including median household income, unemployment rate, poverty
  rate, and the percentage of residents without health insurance.
- A short, plain-language summary explaining potential healthcare
  business opportunities based on the selected indicators.

Economic indicators are displayed separately from shortage scores
because they use different units of measurement.

CareMarket is intended to support preliminary market research
rather than determine whether a healthcare business will succeed.

### 3. Which table holds real data, and where does it come from?

Both tables hold real, publicly available data.

**healthcare_shortages:** Health Professional Shortage Area (HPSA)
data from the Health Resources and Services Administration (HRSA).
The data includes designation names, healthcare types, designation
types, HPSA scores, status, designation population, provider
shortages, and county FIPS codes.

**county_demographics:** U.S. Census Bureau 2024 American Community
Survey (ACS) 5-Year Estimates, Table DP03 (Selected Economic
Characteristics). The table contains one row per county, covering
household income, employment, poverty, and health insurance coverage.

**Data sources:**

- [HRSA Healthcare Shortage Data](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas)
- [Census DP03 – Miami-Dade County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12086)
- [Census DP03 – Broward County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12011)
- [Census DP03 – Palm Beach County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12099)

### 4. Which two tables provide the answer, and how are they connected?

The two tables, `healthcare_shortages` and `county_demographics`,
are joined using `county_fips` as their common identifier.

Each healthcare shortage designation is linked to the economic
profile of its respective county using the following five-digit
FIPS codes:

| County | FIPS Code |
|---|---|
| Miami-Dade | 12086 |
| Broward | 12011 |
| Palm Beach | 12099 |

This allows users to identify where healthcare services are
lacking, understand the economic conditions of each county,
and compare potential opportunities across South Florida.

The relationship between the two tables is one-to-many:
one county can contain multiple healthcare shortage designations.

### 5. What does AI do for the user?

AI interprets the user's plain-language business idea and converts
it into relevant search filters that the application can use.

These include:

- County preference.
- Healthcare type.
- Designation type.
- Minimum shortage score.

If the user does not specify a county, the application searches
all three counties.

Users can review and edit the filters extracted by AI before
running their search.

AI also generates a short, plain-language interpretation of the
results that a small business consultant can share with a client.

The interpretation is based only on the records returned by the
database query. AI should not invent statistics or estimate
unavailable values.

If no records match, the application explains this and suggests
adjusting the search filters.

If the AI request fails, users can still explore the data using
the manual filters.

### Plan Revision

Following feedback from my professor, I expanded the original
geographic scope from Miami-Dade County to include Broward and
Palm Beach counties.

This makes the SQL join more meaningful by connecting healthcare
shortage designations to different county-level economic profiles
and allowing users to compare potential healthcare business
opportunities across South Florida.

Following a subsequent data quality investigation, I also
expanded the dataset to include supplementary facility designations
and introduced a designation status filter to distinguish current
and historical records.

After the external user test, I expanded the AI to interpret detailed business ideas, flag unsupported services and suggest an alternative care type based on a SQL comparison.

---

## How to use it
### Video Walkthrough

[Watch the CareMarket video walkthrough](https://babson.webex.com/babson/ldr.php?RCID=77bd03c72f52f06814c2332c39dc3f42)

**Live application:** [Launch CareMarket](https://caremarket.onrender.com)

**Product:** Run CareMarket locally using the instructions below. A public Render link will be added after deployment.

**Demo video:** Link pending recording and submission.

Enter a healthcare business idea, click one of the three examples to prefill the editable idea field, or choose the filters manually. Review the suggested filters, select **Search market**, then inspect the matching designations, shortage scores and county economic indicators. The AI explains the closest supported care type or flags an unsupported service without preselecting a category. The verified facts include provider shortage FTE and a comparison of current designations and known FTE across care types in the selected counties. Select **Generate AI market interpretation** for qualitative context, a possible alternative care type and next research steps.

To run locally from the repository root:

```bash
uv sync
uv run python db/build.py
MARIMO_DISPLAY_THEME=light uv run marimo run app.py
```

The database is generated from the cleaned CSV files in `db/data/`. The original downloaded raw files are excluded from Git. AI features require the course-approved OpenRouter API key configured privately as `OPENROUTER_API_KEY` in a local `.env` file or in the deployment environment. Manual search works without the key.

## The person who tried it

My external tester was a former colleague from the Florida SBDC at FIU, [tester's name or role]. They entered [the business idea they entered] and [what they did in the app].

Their feedback was that CareMarket should understand more detailed business ideas, suggest alternative healthcare opportunities instead of only evaluating the original idea, and provide more concrete figures. This feedback helped me improve the product for business consultants who may receive a client idea that is more specific than the available data categories.

In response, I expanded the AI filter extraction to explain how a detailed idea maps to a supported healthcare discipline and flag services outside the available HRSA data. I added a SQL-based comparison of current designation counts, under-review counts and known provider shortage FTE across the three supported care types, with a separate count of missing FTE values. The AI can now suggest an alternative care type for preliminary research based on that comparison, while all displayed numerical facts still come directly from SQL. I did not change the database or allow AI-generated numerical claims.

## How I know these numbers are right

I chose the example of a pediatric dental clinic in Broward and checked the corresponding filters: Broward, Dental, All designation types, Current, and a minimum HPSA score of zero. The data cannot isolate pediatric care, so these are general dental shortage results, not pediatric-specific results.

The independent calculation in [`verify_numbers.py`](verify_numbers.py) reads the cleaned CSV files with Python's `csv.DictReader`. It uses a loop to select the matching designations, looks up their county names, and calculates the count, score total, average, maximum and original status breakdown without SQL. The script then compares those results against the same read-only SQL query used by the notebook.

| Metric | Independent Python calculation on the cleaned CSVs | Verified SQL result |
|---|---:|---:|
| Matching designations | 12 | 12 |
| Counties with matches | 1 | 1 |
| Average HPSA score | 17.8 | 17.8 |
| Highest HPSA score | 25 | 25 |
| Designated | 3 | 3 |
| Proposed For Withdrawal | 9 | 9 |

The Python calculation adds the twelve scores to get 214. Dividing 214 by 12 and rounding to one decimal place gives 17.8. This checks the numerical result independently of the SQL aggregation.

To reproduce the comparison, run:

```bash
uv run python verify_numbers.py
```

**Local reproducibility check (December 14, 2026):** I ran the script against my local DuckDB database and received `PASS: Independent Python and SQL results match.` All four numerical benchmarks and the original status counts agreed. After redesigning the dashboard, I repeated the Broward dental search in the live notebook and confirmed the same four displayed values (12, 1, 17.8 and 25), with a sample size of 12 for both score metrics. The join check again reported 12 records before and after the join.

**Final polish verification (December 14, 2026):** I tested a clean local Git clone in a new temporary directory, applied the final interface updates, installed the dependencies, rebuilt DuckDB and launched CareMarket using the README instructions. The independent Python and SQL calculations matched across all four numerical benchmarks: 12 designations, 1 county, an average HPSA score of 17.8 and a highest score of 25. The status breakdown also matched: 3 Designated and 9 Proposed For Withdrawal. The dashboard displayed the same results, with 12 records before and after the filtered join. No missing dependencies or required files were identified.

## Your SQL join and your AI step

### SQL join

In the [notebook's search cell](app.py#L308-L322), the selected filters are passed to `search_market()`. The actual [parameterized SQL and join](market_queries.py#L17-L80) use `county_fips` to connect `healthcare_shortages` with `county_demographics`. I use `?` placeholders with a separate list of values so the user can change filters without directly writing SQL. The query checks that the number of matching records is the same before and after the join, then calculates the county count of designations, average score, and highest score. Because there is one economic profile per county, the relationship is one-to-many.

The additional [provider shortage and care type comparison query](market_queries.py#L127-L164) uses the same parameterized search conditions to calculate total known provider shortage FTE and the number of missing values for all matching records. It separately groups current designations in the selected county or counties by healthcare type, counting current and under-review records and summing the nonmissing FTE values. The comparison intentionally ignores the original healthcare type, status, designation and minimum-score filters; it does not compare HPSA scores across disciplines. The sum of known FTE values can include overlapping designations and does not establish a unique workforce gap or paying demand.

### AI step

The [AI filter extraction cell](app.py#L131-L194) calls [`extract_filters()`](ai_helpers.py#L58) to turn the user's business idea into suggested filters. The user can review or edit them before any search is run. Unsupported target populations are identified explicitly rather than treated as available data filters. Detailed supported ideas receive a short explanation of the mapping; explicitly unsupported services receive a limitation message and no preselected care category.

Once the search is completed, the [verified facts cell](app.py#L542-L568) displays factual numbers and caveats. The [AI interpretation cell](app.py#L598-L638) calls [`interpret_market()`](ai_helpers.py#L312) to send the query summaries, status breakdown, filtered FTE totals and current care type comparison to the model through OpenRouter. I separate SQL-generated numbers from the model's qualitative interpretation so that the model cannot supply the displayed statistics. The model is instructed to interpret only the supplied results and suggest concrete next research steps. It may select an alternative from the validated care types with current designations in the comparison table; the app displays the choice in fixed, preliminary language without AI-generated numbers. When there are no matching records, the notebook skips the interpretation request.

## The verification question

Final verification (December 14, 2026): Following the external user feedback improvements, the live OpenRouter verification suite passed all six tests, and the original AI regression suite passed all four tests. An initial AI response parsing failure was corrected through structured response handling and validation. Independent Python calculations continued to match the SQL results.
One AI output that I did not accept as-is was the original interpretation for a pediatric dental clinic in Broward. It gave a cautious discussion of dental shortages and county economic conditions, but it did not explicitly explain that the data could not isolate pediatric care, did not flag the designations proposed for withdrawal, and omitted the verified counts and scores.

I compared the output with the database query, which returned twelve matches, an average score of 17.8, a maximum score of 25, and nine Proposed For Withdrawal designations. I changed the application to display numerical facts and required caveats in a fixed template using [`market_facts()`](ai_helpers.py#L206), include the status breakdown from SQL, and identify unsupported populations. I restricted the model to qualitative interpretation and next research steps, rather than asking it to calculate or invent numbers. The withdrawal advisory appears only if matching designations are under review; the population caveat appears only when an unsupported target population is identified.

I tested the revised behavior with the live database and OpenRouter. The final recorded run passed all four automated scenarios:

| Test | Main result | Verification |
|---|---|---|
| Pediatric dental clinic in Broward | 12 matches; average 17.8; highest 25 | Population caveat and advisory for 9 under-review designations appear |
| Dental clinic in Miami-Dade | 32 matches; average 18.4; highest 25 | No population caveat; advisory for 14 under-review designations appears |
| Palm Beach mental health, minimum score 26 | No matches | No AI interpretation request |
| Palm Beach mental health, minimum score 0 | 6 matches; average 19.5; highest 22 | No under-review advisory |

After the dashboard redesign, I generated a new live interpretation for the Broward pediatric dental example. It contained three qualitative sentences and two research steps, no numerical claims, a caution about proposed withdrawals, and a statement that county-level results do not establish pediatric demand. The fixed verified facts remained separate from the AI-generated interpretation. The wording about uncertain designation status refers to possible future withdrawal, not to a designation already being withdrawn.

**Final polish verification (December 14, 2026):** Following the final interface updates, I reran the live AI verification script with the approved API key. All four automated test scenarios passed. Separate browser tests confirmed that manual search remained functional when an API key was missing or an AI connection failure was simulated. Both failure scenarios displayed a user-friendly message instead of a Python traceback. The earlier clean-environment test without a private API key could complete only the zero-match scenario; the subsequent successful live run resolved that limitation.

The [verification log](AI-verification.md) records the original interpretation, changes, unsuccessful tests, and the final successful run. The [verification script](verify_ai.py) reproduces the test scenarios. Automated checks do not establish business viability or substitute for a review of qualitative AI claims. The data and database were not changed during this AI correction.
 
**External tester enhancement verification (December 14, 2026):** I added [a dedicated verification script](verify_feedback.py). With simulated AI responses, the detailed mapping, unsupported-service flag, alternative recommendation format, additional mapping examples, independent comparison checks and invalid-model-response checks all passed (6/6). Browser checks with simulated AI also passed for the orthodontics, unsupported-service and Broward comparison workflows. The original regression suite passed with simulated AI responses (4/4), and the independent numerical verification still returned 12, 1, 17.8 and 25. Actual SQL for current Broward dental records returned 106.01 known shortage FTE, with 3 of 12 records missing an FTE value. The comparison totals were also independently checked against the cleaned CSV for each county and all counties. The live verification attempt in the review environment could not complete AI-dependent cases because the private API key was intentionally absent; I will rerun both AI verification scripts locally using the approved key before treating the new model behavior as live-verified.

## Going further

I went beyond the minimum project requirements by investigating why the original cleaning process retained only thirteen records. I expanded the data to include supplementary facility designations, reconciled overlapping records, retained historical designations with clear status labels, and preserved uncertain provider shortage values as missing rather than treating them as zero. This increased the cleaned dataset to 220 records, including 149 current and 71 historical designations.

I also added a two-step AI workflow with editable suggested filters, conditional population and status caveats, and a no-results pathway. By separating verified SQL facts from model interpretation, CareMarket can help a business consultant identify useful research questions without claiming that a shortage proves business viability.

Future enhancements:

- Medicare HPSA bonus and NHSC loan repayment eligibility indicators
- Census tract or ZIP-level locations for each designation
- Spanish and Haitian Creole interface and interpretations
- Downloadable one-page client brief for consultants
- Expansion to all 67 Florida counties and to clinicians, community health centers and workforce programs as users

---

## Supporting technical documentation

### Data Sources and Preparation

| Dataset | Source | Download Date |
|---|---|---|
| Detailed healthcare shortage records | [HRSA](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas) | December 6, 2026 |
| Supplementary healthcare facility records | [HRSA](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas) | December 14, 2026 |
| Miami-Dade demographics | [Census ACS DP03](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12086) | December 6, 2026 |
| Broward demographics | [Census ACS DP03](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12011) | December 13, 2026 |
| Palm Beach demographics | [Census ACS DP03](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12099) | December 13, 2026 |

The Census economic indicators represent the ACS 2020–2024
five-year estimates.

All data used in CareMarket comes from real, publicly available
government datasets.

#### Data Processing Workflow

The [Python data loader](db/load_data.py) prepares the cleaned CSV files from the original datasets, and the [database build script](db/build.py) creates and verifies the relational DuckDB database from those cleaned files.

```mermaid
flowchart LR
    A[HRSA Data] --> C[Data Cleaning]
    B[Census ACS Data] --> C
    C --> D[Clean CSV Files]
    D --> E[DuckDB Database]
    E --> F[SQL Queries]
    F --> G[CareMarket Dashboard]
    G --> H[AI Interpretation]

    classDef source fill:#DCEAF7,stroke:#537899,color:#183B56
    classDef process fill:#E0F2E9,stroke:#49896C,color:#174D36
    classDef product fill:#EDE5FA,stroke:#9270BD,color:#4B3272

    class A,B source
    class C,D,E,F process
    class G,H product
```

---

### Database Structure

CareMarket uses DuckDB as its relational database.

```mermaid
erDiagram
    COUNTY_DEMOGRAPHICS ||--o{ HEALTHCARE_SHORTAGES : contains

    COUNTY_DEMOGRAPHICS {
        varchar county_fips PK
        varchar county_name
        integer median_household_income
        double unemployment_rate
        double poverty_rate
        double uninsured_rate
    }

    HEALTHCARE_SHORTAGES {
        varchar hpsa_id PK
        varchar healthcare_type PK
        varchar county_fips PK, FK
        varchar designation_name
        varchar designation_type
        varchar hpsa_type_code
        integer hpsa_score
        varchar status
        varchar status_group
        double designation_population
        double provider_shortage_fte
        varchar source
    }
```

#### Database Relationships

The `county_fips` field is the primary key in
`county_demographics` and a foreign key in
`healthcare_shortages`.

The healthcare shortages table uses a composite primary key
consisting of healthcare type, HPSA ID, and county FIPS code.

This prevents duplicate designation records within the same
healthcare type and county.

---

### Data Dictionary

#### Table 1: Healthcare Shortages

| Field | Data Type | Description | Source |
|---|---|---|---|
| hpsa_id | VARCHAR | Official HRSA designation identifier | HRSA |
| designation_name | VARCHAR | Name of designated area or facility | HRSA |
| healthcare_type | VARCHAR | Primary Care, Dental, or Mental Health | HRSA |
| designation_type | VARCHAR | Type of shortage designation | HRSA |
| hpsa_type_code | VARCHAR | Official designation category code | HRSA |
| hpsa_score | INTEGER | Healthcare shortage severity score | HRSA |
| status | VARCHAR | Original designation status | HRSA |
| status_group | VARCHAR | Current or Historical classification | Derived |
| county_fips | VARCHAR | Five-digit county identifier | HRSA |
| designation_population | DOUBLE | Population affected by the designation | HRSA |
| provider_shortage_fte | DOUBLE | Additional full-time-equivalent practitioners needed | HRSA |
| source | VARCHAR | Dataset from which the record originated | Derived |

#### Table 2: County Demographics

| Field | Data Type | Description | Source |
|---|---|---|---|
| county_fips | VARCHAR | Five-digit county identifier | Census geography |
| county_name | VARCHAR | County name | Census |
| median_household_income | INTEGER | Median annual household income in dollars | ACS DP03 |
| unemployment_rate | DOUBLE | Unemployment percentage | ACS DP03 |
| poverty_rate | DOUBLE | Percentage of people below the poverty level | ACS DP03 |
| uninsured_rate | DOUBLE | Percentage of the civilian noninstitutionalized population without health insurance | ACS DP03 |

---

### Data Quality Investigation

#### Identifying the Problem

The original data-cleaning process retained only 13 healthcare
shortage designations because it excluded designations proposed
for withdrawal and historical records.

The unexpectedly small number of records prompted further
investigation into the status filtering, duplicate removal,
and availability of facility-level designations.

#### Improving the Dataset

I reviewed the original HRSA datasets and obtained supplementary
facility datasets for Primary Care, Dental, and Mental Health.

The revised data-cleaning process:

- Preserves all three original designation statuses.
- Restricts the geographic scope to the three selected counties.
- Standardizes county FIPS codes as five-digit text identifiers.
- Removes repeated component records using HPSA identifiers,
  healthcare types, and county FIPS codes.
- Includes additional facility-level designations.
- Preserves missing values instead of inventing replacements.
- Converts numeric indicators into appropriate data types.

#### Data Reconciliation

| Healthcare Type | Original Designations | Additional Facilities | Final Records |
|---|---:|---:|---:|
| Primary Care | 83 | 23 | 106 |
| Dental | 53 | 23 | 76 |
| Mental Health | 14 | 24 | 38 |
| **Total** | **150** | **70** | **220** |

The original HRSA CSV files contained 149,021 rows nationwide.
After restricting the records to the selected counties and
removing repeated component records, 150 designation records
remained.

The supplementary facility datasets contributed 73 records
within the selected counties. Three overlapped with existing
designations and were not counted twice.

Consequently, 70 additional facility records were added,
resulting in a final dataset of 220 designation records.

#### Handling Missing Values

During the investigation, three overlapping facility records
reported zero provider shortage in the DBF files while the
corresponding CSV values were blank.

To avoid interpreting potentially missing information as an
actual zero shortage, I treated 54 zero values from newly
added facility records as uncertain and stored them as missing.

Including 21 originally missing values, the final dataset
contains 75 missing or uncertain provider shortage values.

No healthcare designation was deleted because of these
missing values.

#### Status Classification

| Original HRSA Status | CareMarket Classification | Records |
|---|---|---:|
| Designated | Current | 82 |
| Proposed For Withdrawal | Current | 67 |
| Withdrawn | Historical | 71 |
| **Total** | | **220** |

Current designations include both Designated and Proposed For
Withdrawal records.

Designations proposed for withdrawal are retained but identified
as being under review.

The default application view focuses on current designations.
Historical records remain available for additional research.

---

### South Florida Economic Profile

The cleaned Census data provides the following county-level
economic indicators.

| County | Median Household Income | Unemployment | Poverty | Uninsured |
|---|---:|---:|---:|---:|
| Miami-Dade | $71,753 | 4.6% | 14.7% | 13.6% |
| Broward | $77,633 | 5.4% | 12.2% | 12.5% |
| Palm Beach | $83,581 | 5.5% | 11.3% | 13.2% |

Source: U.S. Census Bureau, ACS 2020–2024 Five-Year Estimates,
Table DP03.

These indicators provide economic context for comparing
healthcare market opportunities across the three counties.

---

### Database Verification

The database was built using `db/build.py` and successfully
passed all verification checks.

| Verification Check | Result |
|---|---:|
| County demographic records | 3 |
| Healthcare shortage records before join | 220 |
| Healthcare shortage records after join | 220 |
| Unmatched healthcare shortage records | 0 |
| Current designation records | 149 |
| Historical designation records | 71 |
| Database verification checks | Passed |
 
#### Verifying the SQL Join

```sql
SELECT COUNT(*)
FROM healthcare_shortages AS h
JOIN county_demographics AS c
    ON h.county_fips = c.county_fips;
```

**Result: 220 records.**

The join preserves every healthcare shortage record because
each designation matches exactly one county economic profile.

This confirms that the county FIPS identifiers are consistent
between the two tables and that no healthcare designation
records are lost or multiplied by the join.

---

### Business Intelligence Use Cases

CareMarket is designed to support the following business
research activities:

| Business Question | Application |
|---|---|
| Which county has notable dental shortages? | Preliminary dental practice market research |
| Where are mental health shortages concentrated? | Identifying potential areas of unmet mental health need |
| How do economic conditions differ across counties? | Understanding local market characteristics |
| Which shortage designations have higher severity scores? | Prioritizing areas for additional research |
| Which designations are current or historical? | Distinguishing active shortage signals from historical records |

CareMarket combines healthcare access indicators with economic
context to support more informed conversations between small
business consultants and healthcare entrepreneurs.

---

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and application logic |
| DuckDB | Relational database and SQL queries |
| Marimo | Interactive application interface |
| Polars | Data handling and analysis |
| Altair | Interactive data visualizations |
| Pyshp | Reading supplementary HRSA facility data |
| OpenRouter | AI-powered search interpretation |
| GitHub | Version control and documentation |
| Render | Planned application deployment |

---

### Analytical Limitations

CareMarket is a preliminary market research tool and should
not be interpreted as a comprehensive business feasibility
assessment.

- Healthcare shortage designations may overlap geographically.
- Designation populations should not be added together to
  estimate the number of unique residents affected.
- Shortage scores across different healthcare disciplines
  should not be directly compared.
- Economic indicators represent entire counties, whereas
  individual healthcare shortage designations may cover
  smaller geographic areas, populations, or facilities.
- Some provider shortage values are missing or uncertain.
- Historical designations may no longer represent current
  healthcare market conditions.
- Census economic indicators are survey estimates and are
  subject to sampling uncertainty.
- Healthcare shortages alone do not establish commercial
  demand, profitability, or business viability.

Additional research into competition, reimbursement, operating
costs, location, regulations, and patient demand is necessary
before making an investment decision.

---

*CareMarket: Connecting healthcare access data with business
intelligence to support informed market research.*
