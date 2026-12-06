# CareMarket

## The Plan

### 1. Who is your intended user?

My intended users are small business consultants and healthcare entrepreneurs who are considering opening or advising a healthcare business in Miami-Dade County. A typical user wants to understand where healthcare services are lacking and assess local economic conditions before making a business decision.

My external tester will be a former colleague from the Florida SBDC at FIU, who advises small business clients on similar decisions.

### 2. What does the user choose or type, and what do they see?

The user types a healthcare business idea in plain language, such as "I want to open a dental clinic." They can also select a healthcare type (Primary Care, Dental, or Mental Health) from a dropdown.

The application then displays:

- A table of matching HRSA healthcare shortage designations and their shortage scores.
- Key economic indicators for Miami-Dade County, including median household income, unemployment rate, poverty rate, and the percentage of residents without health insurance.
- An interactive chart comparing shortage scores across matching healthcare shortage designations.
- A short, plain-language summary explaining what the results may mean for the user's business idea.

### 3. Which table holds real data, and where does it come from?

Both tables hold real, publicly available data.

- **healthcare_shortages:** Health Professional Shortage Area (HPSA) data from the Health Resources and Services Administration (HRSA). The data includes designation name, healthcare type, designation type, HPSA score, status, and county FIPS code.

  Source: [HRSA Healthcare Shortage Data](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas)

- **county_demographics:** U.S. Census Bureau 2024 American Community Survey (ACS) 5-Year Estimates, Table DP03 (Selected Economic Characteristics). The data includes household income, employment, poverty, and health insurance coverage for Miami-Dade County.

  Source: [U.S. Census Bureau – DP03](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12086)

### 4. Which two tables provide the answer, and how are they connected?

The `healthcare_shortages` and `county_demographics` tables are joined using `county_fips` as their common identifier.

Each healthcare shortage designation is linked to the economic and demographic profile of Miami-Dade County using its five-digit FIPS code (12086).

This allows users to examine healthcare shortages alongside county-level economic conditions, providing additional context when evaluating potential business opportunities.

### 5. What does AI do for the user?

AI interprets the user's plain-language business idea and converts it into relevant search filters, such as healthcare type, designation type, and minimum shortage score.

It also generates a short summary of the results in accessible business language that a small business consultant could share with a client.

The purpose of AI is to make the data easier to navigate and interpret, helping users conduct preliminary market research and make more informed business decisions.

If the AI request fails, users can still explore the data using the manual dropdown filters.

Write your plan here and commit it before any code.

## How to use it

1. Open this folder in a terminal.
2. `uv sync`
3. `uv run marimo run <your-notebook>.py`, with the path to your notebook in place of `<your-notebook>.py`, angle brackets included.
