# CareMarket — AI verification log

## Before the correction — December 14, 2026

Business idea: I want to open a pediatric dental clinic in Broward.

The manual database check and initial dashboard search agreed: 12 matching designations, one county, average HPSA score 17.8, highest score 25. A separate status query returned Designated: 3; Proposed For Withdrawal: 9.

Actual initial OpenRouter interpretation:

> Broward shows multiple current dental shortage designations with varying scores, including a highest score above the average, suggesting uneven local shortage intensity. County economic indicators provide broad context on income, unemployment, poverty, and uninsurance, but they cover the whole county while shortage designations may apply to smaller areas, populations, or facilities. The tradeoff is that shortage presence can signal access gaps without confirming paying demand, so the economic profile should be treated as context rather than evidence of clinic viability.

| Check | Before |
| --- | --- |
| Exact numerical facts in interpretation | Fail — the helper rejected all numbers |
| Target population limitation | Fail — pediatric-specific limitation absent |
| County-wide, non-pediatric context | Partial — county scope noted, pediatric limitation absent |
| Preliminary language | Pass — no conclusion of viability or paying demand |
| Under-review warning | Fail — the helper did not receive status counts |

## What changed and why

- Kept the existing read-only SQL join, filters and query results. Moved the query function to `market_queries.py` so that the notebook and verification script use exactly the same SQL.
- Added a grouped count of original designation statuses using the same filters as the main query. Checked that the status counts add up to the joined result count. No database or source data changes.
- Added fixed-text summaries, a county-wide scope note, a conditional unsupported-population flag and a conditional withdrawal advisory. Removed the old unconditional warning; retained the under-review status labels on individual records.
- The model receives the status breakdown and returns a qualitative interpretation and concrete next research steps, separately from the verified SQL facts. Numeric claims and malformed output are rejected. No-matches results do not call the interpretation API.
- Source for the next annual review date: [HRSA Federal Register notice, July 1, 2026](https://public-inspection.federalregister.gov/2026-13309.pdf). The notice anticipates resolving designations held in proposed-for-withdrawal status following the September 2025 update by July 1, 2027; the advisory notes that timing depends on applicable notice.

## Retest expectations

| Case | Matches | Counties | Average | Highest | Designated | Under review | Population caveat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A: Broward dental, pediatric | 12 | 1 | 17.8 | 25 | 3 | 9 | Yes |
| B: Miami-Dade dental | 32 | 1 | 18.4 | 25 | 18 | 14 | No |
| C: Palm Beach mental health, min 26 | 0 | 0 | N/A | N/A | 0 | 0 | No |
| D: Palm Beach mental health, min 0 | 6 | 1 | 19.5 | 22 | 6 | 0 | No |

Results below will be appended by the verification script when run on the actual project. The live dashboard and qualitative AI output must be checked before redesign.

## Retest run — 2026-12-14T15:42:52-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).

Error: AI returned an unexpected response.


**Automated result: FAIL**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- FAIL: Test completed


### B. Dental clinic in Miami-Dade

Filters: {'county': 'Miami-Dade', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Miami-Dade', 32, 18.4, 25)]

SQL status counts: [('Designated', 18), ('Proposed For Withdrawal', 14)]


**Fixed database text:**

**Miami-Dade:** 32 matching designations; average HPSA score 18.4; highest score 25 (n = 32).

**Status breakdown:** Designated: 18 · Proposed For Withdrawal: 14 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Under-review advisory:** 14 of 32 matching designations (43.8%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

The filtered results show current dental shortage designations in Miami-Dade, with a mix of designated and proposed-for-withdrawal records, so designation status should be treated as uncertain for the latter. County economic indicators describe the whole county and do not establish demand among any particular population. These results may present opportunities for further investigation into local dental provider availability and access needs, but they do not by themselves demonstrate business viability or paying demand.

**Next research steps**

- Verify current designation status and geographic coverage with HRSA before relying on the filtered records.

- Assess local dental provider availability and investigate demand in the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**Actual AI interpretation and next steps:**

The supplied results indicate current mental health shortage designations in Palm Beach County, but they do not establish service adequacy or demand for any particular population. County economic indicators provide context for the whole county and should not be treated as characteristics of a target population. The designation records may present opportunities for further investigation into local mental health provider availability and access.

**Next research steps**

- Verify current mental health shortage designation status with HRSA for the relevant areas of Palm Beach County.

- Assess local mental health provider availability and investigate demand in the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: AI response format


**Automated total: 3 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

## Retest run — 2026-12-14T15:56:06-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).

Error: AI returned an unexpected response.


**Automated result: FAIL**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- FAIL: Test completed


**Automated total: 0 of 1 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

## Retest run — 2026-12-14T16:05:34-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

Broward County dental shortage records include designated and proposed-for-withdrawal statuses, so current designation status is uncertain and should be verified before use. The county economic indicators describe the whole county rather than a specific target population, and shortage designations may cover only part of the county. These results may present opportunities for further investigation into dental service availability and demand, but they do not establish business viability, paying demand, or shortages for any unsupported population such as pediatric care.

**Next research steps**

- Verify current dental shortage designation status and geographic coverage with HRSA.

- Assess local dental provider availability and investigate demand for the relevant population outside the unsupported pediatric group using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


**Automated total: 1 of 1 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

## Retest run — 2026-12-14T16:08:54-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

The supplied results indicate dental shortage designations in Broward, but many records are proposed for withdrawal, so current status is uncertain and should be verified. County economic indicators describe the broader county rather than a specific target population, and shortage designations may cover only part of the county. These findings may present opportunities for further investigation rather than establishing demand or service adequacy.

**Next research steps**

- Verify current dental shortage designation status and geographic coverage with HRSA.

- Assess local dental provider availability and investigate demand for the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### B. Dental clinic in Miami-Dade

Filters: {'county': 'Miami-Dade', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Miami-Dade', 32, 18.4, 25)]

SQL status counts: [('Designated', 18), ('Proposed For Withdrawal', 14)]


**Fixed database text:**

**Miami-Dade:** 32 matching designations; average HPSA score 18.4; highest score 25 (n = 32).

**Status breakdown:** Designated: 18 · Proposed For Withdrawal: 14 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Under-review advisory:** 14 of 32 matching designations (43.8%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

The filtered results indicate dental shortage designations in Miami-Dade, but the presence of proposed-for-withdrawal records means designation status is uncertain and should be verified before reliance. County-level economic indicators describe the whole county rather than a specific target population, so they may inform context but do not establish demand for any particular group. Shortage designations may cover only part of a county, so the results should not be read as showing that an area is adequately served or as confirming a shortage for an unsupported population.

**Next research steps**

- Verify current dental shortage designation status and geographic coverage with HRSA before relying on the filtered results.

- Assess local dental provider availability and investigate demand among the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**Actual AI interpretation and next steps:**

The current-status filter returned designated mental health shortage records for Palm Beach County, indicating areas that may present opportunities for further investigation. County-level economic indicators describe the broader county and should not be interpreted as specific to a target population. Because some shortage designations can cover only part of a county, local provider availability and demand should be examined directly.

**Next research steps**

- Verify current designation status with HRSA.

- Assess local mental health provider availability and investigate demand in the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: AI response format


**Automated total: 4 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

## Retest run — 2026-12-14T19:28:51-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

The filtered dental shortage results for Broward County include current-designation records, but many are proposed for withdrawal, so their status is uncertain and should be verified before relying on them. County economic indicators describe the whole county and do not establish paying demand or service adequacy for any particular population, including pediatric care. The lack of a pediatric-specific match does not mean that pediatric dental needs are met, and the results may present opportunities for further investigation.

**Next research steps**

- Verify current designation status with HRSA, especially for records proposed for withdrawal.

- Assess local dental provider availability and investigate pediatric dental demand using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### B. Dental clinic in Miami-Dade

Filters: {'county': 'Miami-Dade', 'healthcare_type': 'Dental', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Miami-Dade', 32, 18.4, 25)]

SQL status counts: [('Designated', 18), ('Proposed For Withdrawal', 14)]


**Fixed database text:**

**Miami-Dade:** 32 matching designations; average HPSA score 18.4; highest score 25 (n = 32).

**Status breakdown:** Designated: 18 · Proposed For Withdrawal: 14 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Under-review advisory:** 14 of 32 matching designations (43.8%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**Actual AI interpretation and next steps:**

Filtered dental shortage results for Miami-Dade indicate a mix of designated and proposed-for-withdrawal records, so the current status of some designations remains uncertain and should be verified before use. County economic indicators describe the broader county rather than a specific target population, and they may present opportunities for further investigation into local access and demand. Because shortage designations can cover only part of a county, the absence of a match in a filtered view should not be read as evidence that an area is adequately served.

**Next research steps**

- Verify current dental shortage designation status with HRSA, including proposed-for-withdrawal records, before relying on the filtered results.

- Assess local dental provider availability and investigate demand among the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**Actual AI interpretation and next steps:**

The filtered results show current mental health shortage designations in Palm Beach County, with the listed records marked as designated rather than proposed for withdrawal. County economic indicators describe the broader county context and should not be treated as evidence about a specific target population. These results may present opportunities for further investigation, but they do not by themselves establish paying demand, provider shortages for a particular population, or overall service adequacy.

**Next research steps**

- Verify current designation status and geographic coverage with HRSA before relying on the filtered results.

- Assess local mental health provider availability and investigate demand for the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: AI response format


**Automated total: 4 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.


## External tester enhancements (December 14, 2026)

Following feedback from a former Florida SBDC at FIU colleague, the app now maps detailed ideas to supported disciplines, explains the mapping, and rejects unsupported services without forcing a category. Read-only parameterized SQL supplies the matching provider shortage FTE and a comparison of all three care types in the selected counties. The comparison uses current designations independently of the selected care type, status, score and designation type; it excludes missing FTE values from totals and reports missing counts. No HPSA score comparison is made across care types. The AI receives the comparison and may select at most one available alternative; the app renders its preliminary wording, while all numeric facts remain SQL-derived. The model prose and mapping explanation are checked for numeric claims. No database schema, data, build script, or source CSV was changed.

**Verification scope:** All SQL and independent CSV calculations below used the actual cleaned dataset. Browser tests A–C used simulated AI responses, not a live model. The live attempts could not complete AI-dependent cases because the approved private API key is not available in the review environment. The user's earlier live 4/4 pass was for the previous version only. The new live runs must be completed locally before committing.

### New verification script: simulated AI

Join check: 12 before, 12 after.
Join check: 12 before, 12 after.
Join check: 12 before, 12 after.
## External tester enhancements verification: 2026-12-14T19:41:42-05:00

Mode: SIMULATED AI (fixtures; not a live model). All SQL uses the real cleaned dataset.

### A. Pediatric orthodontics practice in Broward

{'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'Orthodontic services fall under Dental because they focus on oral healthcare.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}
**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.
**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

**PASS**

### B. Physical therapy clinic in Miami-Dade

{'county': 'Miami-Dade', 'healthcare_type': None, 'unsupported_service': True, 'mapping_explanation': '', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}
This service isn't covered by HRSA shortage data, which includes only Primary Care, Dental and Mental Health.

**PASS**

### C. Dental clinic in Broward

**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 14 | 10 | 138.44 | 3 |
| Dental | 12 | 9 | 106.01 | 3 |
| Mental Health | 5 | 1 | 58.54 | 3 |

The displayed shortage designations and recorded provider shortage may warrant further investigation. County economic indicators provide context but do not establish local demand. Some designations are proposed for withdrawal and require status verification.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify provider availability and current designation status with HRSA.

**PASS**

### Additional detailed mapping examples

{'county': 'All counties', 'healthcare_type': 'Mental Health', 'unsupported_service': False, 'mapping_explanation': 'Telehealth therapy falls under Mental Health because the service is psychological care.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['teens']}
{'county': 'All counties', 'healthcare_type': 'Primary Care', 'unsupported_service': False, 'mapping_explanation': 'Family medicine falls under Primary Care because it provides general medical care.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}

**PASS**

### Independent comparison and missing FTE checks

Independent CSV and SQL comparison agrees for every county and all counties. Broward: [('Primary Care', 14, 10, 138.4414, 3), ('Dental', 12, 9, 106.0103, 3), ('Mental Health', 5, 1, 58.54130000000001, 3)]

**PASS**

### Invalid model response guards (simulated)

Rejected numeric prose, out-of-scope alternatives and extra named alternatives.

**PASS**

**Total: 6/6 passed.**


### Independent numerical verification (real SQL and CSV)

```text
Join check: 12 before, 12 after.
CareMarket independent numerical verification
Filters: Broward | Dental | All types | Current | Minimum score 0
Python scores: [17, 17, 17, 17, 15, 15, 17, 15, 15, 25, 19, 25]
Python score total: 214
Matching designations: Python=12 | SQL=12
Matching counties: Python=1 | SQL=1
Average HPSA score: Python=17.8 | SQL=17.8
Highest HPSA score: Python=25 | SQL=25
Original status counts: Python={'Proposed For Withdrawal': 9, 'Designated': 3} | SQL={'Designated': 3, 'Proposed For Withdrawal': 9}
PASS: Independent Python and SQL results match.
```

### Browser checks (simulated AI; real SQL)

```text
UI test A: mapping, population caveat and FTE visible: PASS
Dropdowns after unsupported idea: [{"value":"Miami-Dade","text":"Miami-Dade"},{"value":"Choose healthcare type","text":"Choose healthcare type"},{"value":"All types","text":"All types"},{"value":"Current","text":"Current"}]
UI test B: unsupported service, no forced category or automatic search: PASS
UI test C: comparison table and selected alternative: PASS
```

### Existing AI regression script: simulated AI

Join check: 12 before, 12 after.
A. Pediatric dental clinic in Broward: PASS
Join check: 32 before, 32 after.
B. Dental clinic in Miami-Dade: PASS
Join check: 0 before, 0 after.
C. Palm Beach mental health, minimum score 26 (manual): PASS
Join check: 6 before, 6 after.
D. Palm Beach mental health, minimum score 0 (manual): PASS

## Retest run — 2026-12-14T19:41:42-05:00

Real database; simulated AI fixtures (not live OpenRouter).

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'A dental clinic falls under Dental because it provides oral healthcare.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 14 | 10 | 138.44 | 3 |
| Dental | 12 | 9 | 106.01 | 3 |
| Mental Health | 5 | 1 | 58.54 | 3 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**AI interpretation and next steps (see mode above):**

The displayed shortage designations and recorded provider shortage may warrant further investigation. County economic indicators provide context but do not establish local demand. Some designations are proposed for withdrawal and require status verification.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify provider availability and current designation status with HRSA.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### B. Dental clinic in Miami-Dade

Filters: {'county': 'Miami-Dade', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'A dental clinic falls under Dental because it provides oral healthcare.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Miami-Dade', 32, 18.4, 25)]

SQL status counts: [('Designated', 18), ('Proposed For Withdrawal', 14)]


**Fixed database text:**

**Miami-Dade:** 32 matching designations; average HPSA score 18.4; highest score 25 (n = 32).

**Status breakdown:** Designated: 18 · Proposed For Withdrawal: 14 · Withdrawn: 0

**Provider shortage (FTE):** 181.14. Missing or uncertain FTE: 11 of 32 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 38 | 19 | 224.06 | 11 |
| Dental | 32 | 14 | 181.14 | 11 |
| Mental Health | 18 | 1 | 51.96 | 11 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Under-review advisory:** 14 of 32 matching designations (43.8%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**AI interpretation and next steps (see mode above):**

The displayed shortage designations and recorded provider shortage may warrant further investigation. County economic indicators provide context but do not establish local demand. Some designations are proposed for withdrawal and require status verification.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify provider availability and current designation status with HRSA.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** Not available. Missing or uncertain FTE: 0 of 0 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** 23.27. Missing or uncertain FTE: 5 of 6 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation and next steps (see mode above):**

The displayed shortage designations and recorded provider shortage may warrant further investigation. County economic indicators provide context but do not establish local demand.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify provider availability and current designation status with HRSA.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: AI response format


**Automated total: 4 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

Saved verification results to AI-verification.md

### New verification script: live attempt without key

Join check: 12 before, 12 after.
## External tester enhancements verification: 2026-12-14T19:41:55-05:00

Mode: LIVE OpenRouter. All SQL uses the real cleaned dataset.

### A. Pediatric orthodontics practice in Broward

**FAIL:** AI key is not configured. Use manual search.

### B. Physical therapy clinic in Miami-Dade

**FAIL:** AI key is not configured. Use manual search.

### C. Dental clinic in Broward

**FAIL:** AI key is not configured. Use manual search.

### Additional detailed mapping examples

**FAIL:** AI key is not configured. Use manual search.

### Independent comparison and missing FTE checks

Independent CSV and SQL comparison agrees for every county and all counties. Broward: [('Primary Care', 14, 10, 138.4414, 3), ('Dental', 12, 9, 106.0103, 3), ('Mental Health', 5, 1, 58.54130000000001, 3)]

**PASS**

### Invalid model response guards (simulated)

Rejected numeric prose, out-of-scope alternatives and extra named alternatives.

**PASS**

**Total: 2/6 passed.**


### Existing AI regression script: live attempt without key

A. Pediatric dental clinic in Broward: FAIL
B. Dental clinic in Miami-Dade: FAIL
Join check: 0 before, 0 after.
C. Palm Beach mental health, minimum score 26 (manual): PASS
Join check: 6 before, 6 after.
D. Palm Beach mental health, minimum score 0 (manual): FAIL

## Retest run — 2026-12-14T19:41:56-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Error: AI key is not configured. Use manual search.


**Automated result: FAIL**

- FAIL: Test completed


### B. Dental clinic in Miami-Dade

Error: AI key is not configured. Use manual search.


**Automated result: FAIL**

- FAIL: Test completed


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** Not available. Missing or uncertain FTE: 0 of 0 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** 23.27. Missing or uncertain FTE: 5 of 6 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

Error: AI key is not configured. Use manual search.


**Automated result: FAIL**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- FAIL: Test completed


**Automated total: 1 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.

Saved verification results to AI-verification.md

### Live rerun pending

Run `uv run python verify_feedback.py` and `uv run python verify_ai.py` with the approved local API key, then review the generated qualitative prose. Automated tests do not prove business demand or verify all qualitative claims. Preserve the earlier verification log and append these results.

## External tester enhancements verification: 2026-12-14T19:51:48-05:00

Mode: LIVE OpenRouter. All SQL uses the real cleaned dataset.

### A. Pediatric orthodontics practice in Broward

{'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'Dental is the closest supported discipline because orthodontics is a dental service.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}
**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.
**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

**PASS**

### B. Physical therapy clinic in Miami-Dade

{'county': 'Miami-Dade', 'healthcare_type': None, 'unsupported_service': True, 'mapping_explanation': '', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}
This service isn't covered by HRSA shortage data, which includes only Primary Care, Dental and Mental Health.

**PASS**

### C. Dental clinic in Broward

**FAIL:** AI interpretation could not be read.

### Additional detailed mapping examples

{'county': 'All counties', 'healthcare_type': 'Mental Health', 'unsupported_service': False, 'mapping_explanation': 'The idea belongs to Mental Health because telehealth therapy is a mental health service.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['teens']}
{'county': 'All counties', 'healthcare_type': 'Primary Care', 'unsupported_service': False, 'mapping_explanation': 'Concierge family medicine belongs to Primary Care because it delivers family medicine services.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}

**PASS**

### Independent comparison and missing FTE checks

Independent CSV and SQL comparison agrees for every county and all counties. Broward: [('Primary Care', 14, 10, 138.4414, 3), ('Dental', 12, 9, 106.0103, 3), ('Mental Health', 5, 1, 58.54130000000001, 3)]

**PASS**

### Invalid model response guards (simulated)

Rejected numeric prose, out-of-scope alternatives and extra named alternatives.

**PASS**

**Total: 5/6 passed.**

## External tester enhancements verification: 2026-12-14T19:54:05-05:00

Mode: LIVE OpenRouter. All SQL uses the real cleaned dataset.

### A. Pediatric orthodontics practice in Broward

{'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'The idea is Dental because pediatric orthodontics is a dental specialty.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}
**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.
**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

**PASS**

### B. Physical therapy clinic in Miami-Dade

{'county': 'Miami-Dade', 'healthcare_type': None, 'unsupported_service': True, 'mapping_explanation': '', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}
This service isn't covered by HRSA shortage data, which includes only Primary Care, Dental and Mental Health.

**PASS**

### C. Dental clinic in Broward

**FAIL:** AI returned an unexpected response.

### Additional detailed mapping examples

{'county': 'All counties', 'healthcare_type': 'Mental Health', 'unsupported_service': False, 'mapping_explanation': 'The idea is Mental Health because telehealth therapy for teens is a mental health service.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['teens']}
{'county': 'All counties', 'healthcare_type': 'Primary Care', 'unsupported_service': False, 'mapping_explanation': 'Concierge family medicine is Primary Care because it provides family medicine services.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}

**PASS**

### Independent comparison and missing FTE checks

Independent CSV and SQL comparison agrees for every county and all counties. Broward: [('Primary Care', 14, 10, 138.4414, 3), ('Dental', 12, 9, 106.0103, 3), ('Mental Health', 5, 1, 58.54130000000001, 3)]

**PASS**

### Invalid model response guards (simulated)

Rejected numeric prose, out-of-scope alternatives and extra named alternatives.

**PASS**

**Total: 5/6 passed.**

## AI interpretation response format correction (December 14, 2026)

The user's live external feedback verification returned **5/6 passed**. Test C (Broward dental alternatives) failed with “AI interpretation could not be read”; all other tests, including the independent SQL and CSV comparison, passed. A repeat run also returned 5/6. The existing independent numerical test reported matching Python and SQL results: 12 designations, 1 county, average 17.8, highest 25, and 9 proposed for withdrawal.

The interpretation request now asks for JSON mode and OpenRouter response healing, permits a larger output budget, and retries an invalid interpretation once. If a provider rejects the structured request options, it uses the same model without those options. The application validates the complete object and all prose, then renders the alternative only through its fixed cautious template. Repeated invalid responses are rejected, not replaced with fabricated AI advice. The manual filter extraction request, SQL, data, database and dashboard are unchanged.

The mock enhancement suite passed 6/6, including a malformed response followed by a valid retry and rejection of repeated malformed responses. The mock regression suite passed 4/4, and the independent numerical benchmark passed. Live verification after the response correction is pending until the approved API key is used locally.

Reference: [OpenRouter response healing documentation](https://openrouter.ai/docs/guides/features/plugins/response-healing).

## External tester enhancements verification: 2026-12-14T20:06:19-05:00

Mode: LIVE OpenRouter. All SQL uses the real cleaned dataset.

### A. Pediatric orthodontics practice in Broward

{'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'Dental is the closest supported discipline because orthodontics is a dental service.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}
**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.
**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

**PASS**

### B. Physical therapy clinic in Miami-Dade

{'county': 'Miami-Dade', 'healthcare_type': None, 'unsupported_service': True, 'mapping_explanation': '', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}
This service isn't covered by HRSA shortage data, which includes only Primary Care, Dental and Mental Health.

**PASS**

### C. Dental clinic in Broward

**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 14 | 10 | 138.44 | 3 |
| Dental | 12 | 9 | 106.01 | 3 |
| Mental Health | 5 | 1 | 58.54 | 3 |

The filtered dental results show a known shortage FTE total alongside missing FTE records, so the full shortage magnitude remains uncertain. Current dental designations include both designated and proposed-for-withdrawal records, which makes the current status uncertain and warrants verification before relying on the filtered results. County economic indicators describe the whole county rather than a specific target population and do not by themselves establish demand for a dental clinic.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify current designation and proposed-for-withdrawal status with HRSA before relying on the filtered results.

- Assess local dental provider availability and investigate demand in the relevant population using appropriate external data.

**PASS**

### Additional detailed mapping examples

{'county': 'All counties', 'healthcare_type': 'Mental Health', 'unsupported_service': False, 'mapping_explanation': 'Telehealth therapy for teens belongs to Mental Health because therapy is a mental health service.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['teens']}
{'county': 'All counties', 'healthcare_type': 'Primary Care', 'unsupported_service': False, 'mapping_explanation': 'Primary Care is the closest supported discipline because concierge family medicine provides primary care services.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': []}

**PASS**

### Independent comparison and missing FTE checks

Independent CSV and SQL comparison agrees for every county and all counties. Broward: [('Primary Care', 14, 10, 138.4414, 3), ('Dental', 12, 9, 106.0103, 3), ('Mental Health', 5, 1, 58.54130000000001, 3)]

**PASS**

### Invalid model response guards (simulated)

Rejected numeric prose, out-of-scope alternatives and extra named alternatives. Recovered from malformed JSON with one validated retry; rejected repeated malformed JSON.

**PASS**

**Total: 6/6 passed.**

## Retest run — 2026-12-14T20:07:28-05:00

Live database; OpenRouter for tests with matches. Manual filters for C and D.

SQL numbers and caveats are fixed text; AI prose is logged separately.


### A. Pediatric dental clinic in Broward

Filters: {'county': 'Broward', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'The idea belongs to Dental because it is a pediatric dental clinic.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': ['pediatric care (children)'], 'status': 'Current'}

SQL county summary: [('Broward', 12, 17.8, 25)]

SQL status counts: [('Designated', 3), ('Proposed For Withdrawal', 9)]


**Fixed database text:**

**Broward:** 12 matching designations; average HPSA score 17.8; highest score 25 (n = 12).

**Status breakdown:** Designated: 3 · Proposed For Withdrawal: 9 · Withdrawn: 0

**Provider shortage (FTE):** 106.01. Missing or uncertain FTE: 3 of 12 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 14 | 10 | 138.44 | 3 |
| Dental | 12 | 9 | 106.01 | 3 |
| Mental Health | 5 | 1 | 58.54 | 3 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Population limitation: pediatric care (children).** The available HRSA data and search filters do not isolate this population. The results describe the selected care type generally and cannot establish shortages specifically for this group.

**Under-review advisory:** 9 of 12 matching designations (75.0%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**AI interpretation and next steps (see mode above):**

The filtered dental results show a known shortage FTE total, but missing FTE records leave the full shortage uncertain. Several current dental designations are proposed for withdrawal, so current status should be treated cautiously. County economic indicators describe the whole county and do not establish demand for a pediatric dental clinic.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify current designation status with HRSA, including proposed-for-withdrawal records.

- Assess local dental provider availability and investigate pediatric dental demand using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Pediatric population named

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### B. Dental clinic in Miami-Dade

Filters: {'county': 'Miami-Dade', 'healthcare_type': 'Dental', 'unsupported_service': False, 'mapping_explanation': 'The idea belongs to Dental because it is a dental clinic.', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Miami-Dade', 32, 18.4, 25)]

SQL status counts: [('Designated', 18), ('Proposed For Withdrawal', 14)]


**Fixed database text:**

**Miami-Dade:** 32 matching designations; average HPSA score 18.4; highest score 25 (n = 32).

**Status breakdown:** Designated: 18 · Proposed For Withdrawal: 14 · Withdrawn: 0

**Provider shortage (FTE):** 181.14. Missing or uncertain FTE: 11 of 32 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 38 | 19 | 224.06 | 11 |
| Dental | 32 | 14 | 181.14 | 11 |
| Mental Health | 18 | 1 | 51.96 | 11 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.

**Under-review advisory:** 14 of 32 matching designations (43.8%) are Proposed For Withdrawal. They may be withdrawn when HRSA publishes its next annual list, due by July 1, 2027. Confirm their latest status with HRSA; withdrawal depends on the applicable notice. [HRSA Federal Register notice](https://public-inspection.federalregister.gov/2026-13309.pdf).


**AI interpretation and next steps (see mode above):**

The filtered dental results show current designations alongside proposed-for-withdrawal records, so designation status is uncertain and should be treated cautiously. Known shortage FTE is substantial, while missing FTE records add uncertainty about the full shortage picture. County economic indicators describe the whole county and do not by themselves establish demand for dental services.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify current designation status with HRSA, including proposed-for-withdrawal records.

- Assess local dental provider availability and investigate demand in the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: Advisory count and date

- PASS: AI response format


### C. Palm Beach mental health, minimum score 26 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 26, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: []

SQL status counts: []


**Fixed database text:**

No matches. Try loosening the selected filters.

**Status breakdown:** Designated: 0 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** Not available. Missing or uncertain FTE: 0 of 0 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation:** Not requested (no matches).


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: No AI call on zero results

- PASS: Clear no-match message


### D. Palm Beach mental health, minimum score 0 (manual)

Filters: {'county': 'Palm Beach', 'healthcare_type': 'Mental Health', 'designation_type': 'All types', 'minimum_score': 0, 'unsupported_populations': [], 'status': 'Current'}

SQL county summary: [('Palm Beach', 6, 19.5, 22)]

SQL status counts: [('Designated', 6)]


**Fixed database text:**

**Palm Beach:** 6 matching designations; average HPSA score 19.5; highest score 22 (n = 6).

**Status breakdown:** Designated: 6 · Proposed For Withdrawal: 0 · Withdrawn: 0

**Provider shortage (FTE):** 23.27. Missing or uncertain FTE: 5 of 6 matching designation records. FTE means full-time equivalent. The sum includes only known values; designations can overlap, so it is not a count of unique practitioners needed.

| Care type | Current designations | Under review | Known shortage FTE | Missing FTE records |
|---|---:|---:|---:|---:|
| Primary Care | 15 | 9 | 66.17 | 5 |
| Dental | 9 | 4 | 62.20 | 5 |
| Mental Health | 6 | 0 | 23.27 | 5 |

**County-wide data:** Economic indicators describe the whole county, not pediatric or other specific target populations. Indicator denominators vary; some shortage designations cover only part of a county.


**AI interpretation and next steps (see mode above):**

The filtered results show current designations with known shortage FTE, while missing FTE records leave the shortage picture uncertain. The county economic indicators describe the whole county and do not establish demand for a specific population or service. These findings may present opportunities for further investigation rather than evidence of established need or viability.

**Alternative to research:** Primary Care may be worth exploring based on the current designation comparison above. Verify the designation status, completeness of shortage figures and local demand before drawing conclusions.

**Next research steps**

- Verify current designation status and geographic coverage with HRSA.

- Assess local provider availability and investigate demand in the relevant population using appropriate external data.


**Automated result: PASS**

- PASS: Correct filters

- PASS: Four numerical benchmarks

- PASS: Status counts

- PASS: County-wide caveat

- PASS: Conditional population caveat

- PASS: Conditional withdrawal advisory

- PASS: AI response format


**Automated total: 4 of 4 passed.**

Qualitative claims and proposed research steps still require human review; passing automated checks does not establish business viability or validate every factual implication of AI prose. Review the output above and the live UI before redesign.
