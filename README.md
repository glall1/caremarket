# CareMarket

*Healthcare Market Intelligence for South Florida*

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

---

## Data Sources and Preparation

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

### Data Processing Workflow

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

## Database Structure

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

### Database Relationships

The `county_fips` field is the primary key in
`county_demographics` and a foreign key in
`healthcare_shortages`.

The healthcare shortages table uses a composite primary key
consisting of healthcare type, HPSA ID, and county FIPS code.

This prevents duplicate designation records within the same
healthcare type and county.

---

## Data Dictionary

### Table 1: Healthcare Shortages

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

### Table 2: County Demographics

| Field | Data Type | Description | Source |
|---|---|---|---|
| county_fips | VARCHAR | Five-digit county identifier | Census geography |
| county_name | VARCHAR | County name | Census |
| median_household_income | INTEGER | Median annual household income in dollars | ACS DP03 |
| unemployment_rate | DOUBLE | Unemployment percentage | ACS DP03 |
| poverty_rate | DOUBLE | Percentage of people below the poverty level | ACS DP03 |
| uninsured_rate | DOUBLE | Percentage of the civilian noninstitutionalized population without health insurance | ACS DP03 |

---

## Data Quality Investigation

### Identifying the Problem

The original data-cleaning process retained only 13 healthcare
shortage designations because it excluded designations proposed
for withdrawal and historical records.

The unexpectedly small number of records prompted further
investigation into the status filtering, duplicate removal,
and availability of facility-level designations.

### Improving the Dataset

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

### Data Reconciliation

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

### Handling Missing Values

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

### Status Classification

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

## South Florida Economic Profile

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

## Database Verification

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

### Verifying the SQL Join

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

## Business Intelligence Use Cases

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

## Technology Stack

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

## Analytical Limitations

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

*CareMarket — Connecting healthcare access data with business
intelligence to support informed market research.*
