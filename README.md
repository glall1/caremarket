# CareMarket

## The Plan

### 1. Who is your intended user?

My intended users are small business consultants and healthcare entrepreneurs who are considering opening or advising a healthcare business in South Florida, specifically Miami-Dade, Broward, and Palm Beach counties. A typical user wants to understand where healthcare services are lacking, assess local economic conditions, and compare potential business opportunities across the three counties.

My external tester will be a former colleague from the Florida SBDC at FIU, who advises small business clients on similar decisions.

### 2. What does the user choose or type, and what do they see?

The user types a healthcare business idea in plain language, such as "I want to open a pediatric dental clinic in Broward." They can also use two manual filters:

- A county selector with Miami-Dade, Broward, Palm Beach, or all three counties.
- A healthcare type dropdown with Primary Care, Dental, or Mental Health.

The application then displays:

- A table of matching HRSA healthcare shortage designations, including their shortage scores and respective counties.
- An interactive chart comparing healthcare shortage scores across the selected counties.
- A separate panel of economic indicators for each selected county, including median household income, unemployment rate, poverty rate, and the percentage of residents without health insurance. These indicators are displayed separately because they use different units of measurement than healthcare shortage scores.
- A short, plain-language summary explaining which counties may offer promising opportunities based on the selected healthcare and economic indicators.

CareMarket is intended to support preliminary market research rather than determine whether a healthcare business will succeed.

### 3. Which table holds real data, and where does it come from?

Both tables hold real, publicly available data.

- **healthcare_shortages:** Health Professional Shortage Area (HPSA) data from the Health Resources and Services Administration (HRSA). The data includes designation name, healthcare type, designation type, HPSA score, status, and county FIPS code for designations in Miami-Dade, Broward, and Palm Beach counties.

- **county_demographics:** U.S. Census Bureau 2024 American Community Survey (ACS) 5-Year Estimates, Table DP03 (Selected Economic Characteristics). The table contains one row per county, covering household income, employment, poverty, and health insurance coverage for Miami-Dade, Broward, and Palm Beach.

**Data sources:**

- [HRSA Healthcare Shortage Data](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas)
- [Census DP03 – Miami-Dade County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12086)
- [Census DP03 – Broward County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12011)
- [Census DP03 – Palm Beach County](https://data.census.gov/table/ACSDP5Y2024.DP03?g=050XX00US12099)

### 4. Which two tables provide the answer, and how are they connected?

The two tables, `healthcare_shortages` and `county_demographics`, are joined using `county_fips` as their common identifier.

Each healthcare shortage designation is linked to the economic profile of its respective county using the following five-digit FIPS codes:

- Miami-Dade: 12086
- Broward: 12011
- Palm Beach: 12099

This allows users to identify where healthcare services are lacking, understand the economic conditions of each county, and compare potential opportunities across the three counties.

### 5. What does AI do for the user?

AI interprets the user's plain-language business idea and converts it into relevant search filters that the application can use, including:

- County preference (for example, Broward).
- Healthcare type (for example, Dental).
- Designation type (for example, geographic area or facility).
- Minimum shortage score.

If the user does not specify a county, the application searches all three counties.

AI also generates a short, plain-language interpretation of the results that a small business consultant can share with a client. The purpose of AI is to make the data easier to navigate and interpret, helping users conduct preliminary market research and make more informed business decisions.

If the AI request fails, users can still explore the data using the manual county and healthcare type dropdowns.

### Plan Revision

Following feedback from my professor, I expanded the original geographic scope from Miami-Dade County to include Broward and Palm Beach counties. This makes the SQL join more meaningful by connecting healthcare shortage designations to different county-level economic profiles and allowing users to compare potential healthcare business opportunities across South Florida.
