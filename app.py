import marimo

__generated_with = "0.25.1"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import altair as alt

    return alt, duckdb, mo


@app.cell
def _(duckdb):
    def search_market(county, care, designation, status, minimum):

        county_codes = {
            "All counties": "All",
            "Miami-Dade": "12086",
            "Broward": "12011",
            "Palm Beach": "12099",
        }

        code = county_codes[county]

        filters = """
            WHERE (h.county_fips = ? OR ? = 'All')
              AND h.healthcare_type = ?
              AND (h.status_group = ? OR ? = 'All')
              AND (
                  CASE
                      WHEN h.designation_type IN (
                          'Geographic HPSA',
                          'High Needs Geographic HPSA'
                      ) THEN 'Geographic area'
                      WHEN h.designation_type = 'HPSA Population'
                          THEN 'Population group'
                      ELSE 'Facility'
                  END = ? OR ? = 'All types'
              )
              AND h.hpsa_score >= ?
        """

        params = [
            code, code, care, status, status,
            designation, designation, minimum,
        ]

        joined = """
            FROM healthcare_shortages AS h
            JOIN county_demographics AS c
              ON h.county_fips = c.county_fips
        """ + filters

        with duckdb.connect(
            "db/database.duckdb", read_only=True
        ) as con:

            before = con.execute(
                "SELECT COUNT(*) FROM healthcare_shortages AS h"
                + filters,
                params,
            ).fetchone()[0]

            after = con.execute(
                "SELECT COUNT(*) " + joined,
                params,
            ).fetchone()[0]

            if before != after:
                raise ValueError("County join verification failed.")

            summary = con.execute("""
                SELECT c.county_name,
                       COUNT(*),
                       ROUND(AVG(h.hpsa_score), 1),
                       MAX(h.hpsa_score)
            """ + joined + """
                GROUP BY c.county_name
                ORDER BY AVG(h.hpsa_score) DESC
            """, params).fetchall()

            matches = con.execute("""
                SELECT c.county_name,
                       h.designation_name,
                       h.designation_type,
                       h.hpsa_score,
                       h.status,
                       h.designation_population,
                       h.provider_shortage_fte,
                       h.hpsa_id
            """ + joined + """
                ORDER BY h.hpsa_score DESC, h.hpsa_id
                LIMIT 100
            """, params).fetchall()

            economic = con.execute("""
                SELECT county_name,
                       median_household_income,
                       unemployment_rate,
                       poverty_rate,
                       uninsured_rate
                FROM county_demographics
                WHERE county_fips = ? OR ? = 'All'
                ORDER BY county_name
            """, [code, code]).fetchall()

        print(f"Join check: {before} before, {after} after.")

        return after, summary, matches, economic

    return (search_market,)


@app.cell
def _(mo):
    mo.Html("""
        <div style="background:#103B46;color:white;padding:34px;
                    border-radius:18px;border-bottom:5px solid #3BC4AD;">

            <div style="font-size:38px;font-weight:750;">
                CareMarket
            </div>

            <div style="font-size:19px;margin-top:8px;">
                Healthcare market intelligence for South Florida
            </div>

            <div style="font-size:14px;color:#C5EDE6;margin-top:12px;">
                Miami-Dade · Broward · Palm Beach
            </div>

        </div>
    """)
    return


@app.cell
def _(mo):

    county = mo.ui.dropdown(
        options=[
            "All counties",
            "Miami-Dade",
            "Broward",
            "Palm Beach"
        ],
        value="All counties",
        label="County",
        full_width=True,
    )

    care = mo.ui.dropdown(
        options=[
            "Primary Care",
            "Dental",
            "Mental Health"
        ],
        value="Dental",
        label="Healthcare type",
        full_width=True,
    )

    designation = mo.ui.dropdown(
        options=[
            "All types",
            "Geographic area",
            "Population group",
            "Facility"
        ],
        value="All types",
        label="Designation type",
        full_width=True,
    )

    status = mo.ui.dropdown(
        options=["Current", "Historical", "All"],
        value="Current",
        label="Status",
        full_width=True,
    )

    minimum = mo.ui.slider(
        start=0,
        stop=26,
        step=1,
        value=0,
        label="Minimum shortage score",
        show_value=True,
    )

    mo.vstack([
        mo.md("## Explore healthcare opportunities"),
        mo.hstack(
            [county, care, designation, status],
            align="start"
        ),
        minimum,
    ])
    return care, county, designation, minimum, status


@app.cell
def _(care, county, designation, minimum, search_market, status):

    matched_count, summary_rows, match_rows, economic_rows = search_market(
        county.value,
        care.value,
        designation.value,
        status.value,
        minimum.value,
    )
    return economic_rows, match_rows, matched_count, summary_rows


@app.cell
def _(matched_count, mo, summary_rows):

    def metric(label, value):

        return mo.Html(f"""
            <div style="padding:20px;border:1px solid #B6DAD5;
                        border-left:5px solid #168B87;border-radius:12px;">

                <div style="font-size:14px;opacity:.8;">
                    {label}
                </div>

                <div style="font-size:32px;font-weight:700;">
                    {value}
                </div>

            </div>
        """)

    highest = "—"

    for summary_row in summary_rows:
        if highest == "—" or summary_row[3] > highest:
            highest = summary_row[3]

    mo.hstack([
        metric("Matching designations", matched_count),
        metric("Counties with matches", len(summary_rows)),
        metric(f"Highest score · n = {matched_count}", highest),
    ], widths="equal")
    return


@app.cell
def _(care, mo):
    mo.md(f"""
    ## {care.value} shortage scores by county
    """)
    return


@app.cell
def _(alt, mo, summary_rows):

    chart_data = []

    for _name, _count, _average, _highest in summary_rows:

        chart_data.append({
            "County": _name,
            "Average score": _average,
            "Highest score": _highest,
            "Designations": _count,
            "Sample size": f"n = {_count}",
        })

    if chart_data:

        base = alt.Chart(
            alt.Data(values=chart_data)
        ).encode(
            y=alt.Y(
                "County:N",
                title=None,
                sort="-x"
            ),
            x=alt.X(
                "Average score:Q",
                title="Average HPSA score",
                scale=alt.Scale(domain=[0, 30])
            ),
            tooltip=[
                "County:N",
                "Average score:Q",
                "Highest score:Q",
                "Designations:Q"
            ],
        )

        bars = base.mark_bar(
            color="#168B87",
            cornerRadiusEnd=5
        )

        labels = base.mark_text(
            align="left",
            dx=7
        ).encode(
            text="Sample size:N"
        )

        chart = (bars + labels).properties(height=220)

        chart_view = mo.ui.altair_chart(
            chart,
            chart_selection=False,
            legend_selection=False
        )

    else:

        chart_view = mo.md(
            "No records match. Try loosening a filter."
        )

    chart_view
    return


@app.cell
def _(mo, summary_rows):

    summary_table = []

    for _name, _count, _average, _highest in summary_rows:

        summary_table.append({
            "County": _name,
            "Matching designations": _count,
            "Average HPSA score": _average,
            "Highest HPSA score": _highest,
        })

    if summary_table:
        mo.vstack([
            mo.ui.table(summary_table, selection=None),
            mo.md(
                "Sample sizes count designation records, not unique patients."
            ),
        ])
    return


@app.cell
def _(economic_rows, mo):

    economic_table = []

    for _name, _income, _unemployment, _poverty, _uninsured in economic_rows:

        economic_table.append({
            "County": _name,
            "Median household income": f"${_income:,}",
            "Unemployment": f"{_unemployment:.1f}%",
            "Poverty": f"{_poverty:.1f}%",
            "Uninsured": f"{_uninsured:.1f}%",
        })

    mo.vstack([
        mo.md("## County economic profile"),
        mo.ui.table(economic_table, selection=None),
        mo.md("County-wide estimates · Census ACS 2020 to 2024"),
    ])
    return


@app.cell
def _(match_rows, matched_count, mo):

    results = []

    for (
        _name, _title, _kind, _score,
        _state, _population, _shortage, _hpsa_id
    ) in match_rows:

        if _state == "Proposed For Withdrawal":
            _state = "Proposed For Withdrawal — under review"

        results.append({
            "County": _name,
            "Designation": _title,
            "Designation type": _kind,
            "Score": _score,
            "Status": _state,
            "Population affected": _population,
            "Provider shortage (FTE)": _shortage,
            "HPSA ID": _hpsa_id,
        })

    if results:

        result_view = mo.ui.table(
            results,
            page_size=10,
            selection=None
        )

    else:

        result_view = mo.md(
            "No matching designations. Try loosening your filters."
        )

    mo.vstack([
        mo.md(
            f"## Matching designations\n"
            f"Showing {len(results)} of {matched_count} matches."
        ),
        result_view,
        mo.md(
            "Blank provider shortage values indicate missing "
            "or uncertain information."
        ),
        mo.md(
            "Proposed-for-withdrawal designations are under review. "
            "Some may be withdrawn by mid-2027, depending on "
            "the applicable HRSA notice."
        ),
    ])
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    **Sources:** [HRSA HPSA data](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas)
    (downloaded December 6 and 14, 2026) · Census ACS 2020 to 2024.

    Economic indicators describe whole counties, while shortage
    designations may cover smaller areas, populations or facilities.

    Designation populations can overlap. CareMarket supports
    preliminary market research rather than predicting
    business success.
    """)
    return


if __name__ == "__main__":
    app.run()
