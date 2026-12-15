import marimo

__generated_with = "0.25.1"

app = marimo.App(
    width="full",
    app_title="CareMarket",
    css_file="caremarket.css",
)


@app.cell
def _():
    import marimo as mo
    import altair as alt
    ai_unavailable = "AI suggestions are unavailable right now. You can still search using the filters below."
    score_help = ("Shortage severity score. Primary Care and Mental Health range from 0 to 25, "
                  "Dental from 0 to 26. Higher means a more severe shortage. "
                  "Scores should not be compared across care types.")
    current_help = "Designated or proposed for withdrawal. Both are still in effect."
    review_help = ("Proposed for withdrawal. May be withdrawn when HRSA publishes its next list, "
                   "due by July 1, 2027.")
    from ai_helpers import (extract_filters, interpret_market, market_facts,
                            UNSUPPORTED_SERVICE_MESSAGE)
    from market_queries import market_details, search_market
    # A visual container; it does not change data or run queries.
    def panel(content, extra_class=""):
        return mo.Html(
            f'<section class="cm-panel {extra_class}">{content}</section>'
        )

    return (ai_unavailable, alt, current_help, extract_filters, interpret_market,
            market_details, market_facts, mo, panel, review_help, score_help, search_market,
            UNSUPPORTED_SERVICE_MESSAGE)


@app.cell
def _(mo):
    mo.Html("""
        <header class="cm-header">
            <div class="cm-brand">
                <span class="cm-logo" aria-hidden="true"></span>
                <div>
                    <div class="cm-wordmark">CareMarket</div>
                    <div class="cm-brand-subtitle">Healthcare market intelligence</div>
                </div>
            </div>
            <div class="cm-region">
                <span class="cm-region-dot" aria-hidden="true"></span>
                South Florida
                <small>Miami-Dade · Broward · Palm Beach</small>
            </div>
        </header>
        <div class="cm-intro">
            <h1>Explore healthcare opportunities</h1>
            <p>Research healthcare shortage designations and local economic conditions
               across South Florida before choosing a market.</p>
        </div>
    """)
    return


@app.cell
def _(mo):
    # Each example fills the editable form, without submitting an AI request.
    get_example, set_example = mo.state("")

    return get_example, set_example


@app.cell
def _(mo, set_example):
    def fill_broward(_):
        set_example("Pediatric dental clinic in Broward")

    def fill_palm_beach(_):
        set_example("Mental health practice in Palm Beach")

    def fill_miami_dade(_):
        set_example("Primary care clinic in Miami-Dade")

    example_broward = mo.ui.button(
        label="Pediatric dental clinic in Broward",
        on_click=fill_broward,
    )
    example_palm_beach = mo.ui.button(
        label="Mental health practice in Palm Beach",
        on_click=fill_palm_beach,
    )
    example_miami_dade = mo.ui.button(
        label="Primary care clinic in Miami-Dade",
        on_click=fill_miami_dade,
    )
    return example_broward, example_miami_dade, example_palm_beach


@app.cell
def _(example_broward, example_miami_dade, example_palm_beach, get_example, mo, panel):

    idea_form = mo.ui.text_area(
        value=get_example(),
        placeholder="I want to open a pediatric dental clinic in Broward.",
        rows=2,
        max_length=500,
        full_width=True,
        label="Describe your healthcare business idea",
    ).form(
        submit_button_label="Suggest search filters",
        bordered=False,
    )

    panel(
        mo.vstack([
            mo.Html('<h2>AI-powered market search</h2>'),
            mo.md(
                "Describe your business idea to get suggested filters, "
                "or explore using the manual filters below."
            ),
            mo.Html('<div class="cm-example-label">Try an example</div>'),
            mo.Html(
                f'<div class="cm-example-grid">{example_broward}{example_palm_beach}{example_miami_dade}</div>'
            ),
            idea_form,
        ], gap=0.55),
        "cm-form cm-idea",
    )

    return (idea_form,)


@app.cell
def _(ai_unavailable, extract_filters, idea_form, mo, UNSUPPORTED_SERVICE_MESSAGE):

    ai_defaults = {
        "county": "All counties",
        "healthcare_type": "Dental",
        "designation_type": "All types",
        "minimum_score": 0,
        "unsupported_populations": [],
        "unsupported_service": False,
        "mapping_explanation": "",
    }

    ai_feedback = "Select your preferred filters below."

    if idea_form.value is not None and not idea_form.value.strip():
        ai_feedback = "Enter a healthcare business idea first, or use the filters below."

    elif idea_form.value is not None:

        try:

            ai_defaults = extract_filters(idea_form.value)

            ai_feedback = (
                "AI suggestions received. Review or edit the filters "
                "before selecting Search market."
            )

            if ai_defaults["unsupported_service"]:
                ai_defaults["healthcare_type"] = "Choose healthcare type"
                ai_feedback = UNSUPPORTED_SERVICE_MESSAGE
            elif ai_defaults["healthcare_type"] is None:

                ai_defaults["healthcare_type"] = "Choose healthcare type"

                ai_feedback = (
                    "AI could not identify a specific healthcare type. "
                    "Please select one manually."
                )

        except Exception:
            # The UI boundary must never expose provider errors or tracebacks.
            ai_feedback = ai_unavailable

    feedback_views = [mo.md(ai_feedback)]

    if ai_defaults["mapping_explanation"] and not ai_defaults["unsupported_service"]:
        feedback_views.append(mo.md(
            "**Care type mapping:** " + ai_defaults["mapping_explanation"]
        ))

    if ai_defaults["unsupported_populations"] and not ai_defaults["unsupported_service"]:
        _populations = ", ".join(ai_defaults["unsupported_populations"])
        feedback_views.append(mo.md(
            f"**Population limitation:** {_populations}. "
            "This population cannot be used as a search filter."
        ))

    mo.Html(
        f'<div class="cm-feedback" role="status">{mo.vstack(feedback_views, gap=0.25)}</div>'
    )

    return (ai_defaults,)


@app.cell
def _(ai_defaults, current_help, mo, panel, score_help):

    search_form = mo.Html("""
        <div class="cm-filter-grid">
            <div>{county}</div>
            <div>{healthcare_type}</div>
            <div>{designation_type}</div>
            <div>{status}</div>
            <div class="cm-score-filter">
                {minimum_score}
            </div>
        </div>
    """).batch(

        county=mo.ui.dropdown(
            options=[
                "All counties", "Miami-Dade",
                "Broward", "Palm Beach"
            ],
            value=ai_defaults["county"],
            label="County",
            full_width=True,
        ),

        healthcare_type=mo.ui.dropdown(
            options=[
                "Choose healthcare type",
                "Primary Care",
                "Dental",
                "Mental Health"
            ],
            value=ai_defaults["healthcare_type"],
            label="Healthcare type",
            full_width=True,
        ),

        designation_type=mo.ui.dropdown(
            options=[
                "All types",
                "Geographic area",
                "Population group",
                "Facility"
            ],
            value=ai_defaults["designation_type"],
            label="Designation type",
            full_width=True,
        ),

        status=mo.ui.dropdown(
            options=["Current", "Historical", "All"],
            value="Current",
            label="Status",
            full_width=True,
        ),

        minimum_score=mo.ui.slider(
            start=0,
            stop=26,
            step=1,
            value=ai_defaults["minimum_score"],
            label="Minimum shortage score",
            show_value=True,
            full_width=True,
        ),

    ).form(
        submit_button_label="Search market",
        bordered=False,
    )

    panel(
        mo.vstack([
            mo.Html('<h2>Review search filters</h2>'),
            mo.md("Confirm or adjust the filters before running your search."),
            search_form,
            mo.Html(
                f'<p class="cm-section-note"><strong>Current:</strong> {current_help}</p>'
                f'<p class="cm-section-note"><strong>HPSA score:</strong> {score_help}</p>'
            ),
        ], gap=0.55),
        "cm-form cm-filter-panel",
    )

    return (search_form,)


@app.cell
def _(ai_defaults, market_details, mo, search_form, search_market):

    mo.stop(
        search_form.value is None,
        mo.Html(
            '<div class="cm-empty"><strong>Ready to explore?</strong>'
            '<p>Review your filters and select <b>Search market</b> to see results.</p></div>'
        )
    )

    selected_filters = dict(search_form.value)
    selected_filters["unsupported_populations"] = []
    if (
        not ai_defaults["unsupported_service"]
        and selected_filters["healthcare_type"] == ai_defaults["healthcare_type"]
    ):
        selected_filters["unsupported_populations"] = ai_defaults["unsupported_populations"]

    mo.stop(
        selected_filters["healthcare_type"] == "Choose healthcare type",
        mo.md("Please select a healthcare type.")
    )

    matched_count, summary_rows, match_rows, economic_rows, status_rows = search_market(
        selected_filters["county"],
        selected_filters["healthcare_type"],
        selected_filters["designation_type"],
        selected_filters["status"],
        selected_filters["minimum_score"],
    )

    fte_result, comparison_rows = market_details(
        selected_filters["county"],
        selected_filters["healthcare_type"],
        selected_filters["designation_type"],
        selected_filters["status"],
        selected_filters["minimum_score"],
    )

    return (
        comparison_rows,
        economic_rows,
        fte_result,
        match_rows,
        matched_count,
        selected_filters,
        status_rows,
        summary_rows,
    )


@app.cell
def _(matched_count, mo, selected_filters, summary_rows):
    # All metric values come directly from the existing SQL results.
    def metric(label, value, detail="", highlight=False):
        accent = " cm-metric-highlight" if highlight else ""
        return f"""
            <div class="cm-metric{accent}">
                <div class="cm-kpi-label">{label}</div>
                <div class="cm-kpi-value">{value}</div>
                <div class="cm-kpi-detail">{detail}</div>
            </div>
        """

    highest = "—"
    for summary_row in summary_rows:
        if highest == "—" or summary_row[3] > highest:
            highest = summary_row[3]

    cards = [
        metric("Matching designations", matched_count, "HPSA designation records", True),
        metric("Counties with matches", len(summary_rows), "Within South Florida"),
    ]

    # A single county's average is available directly from SQL.
    # For multiple counties, show the individual averages in the chart instead.
    if len(summary_rows) == 1:
        cards.append(metric(
            "Average HPSA score", f"{summary_rows[0][2]:.1f}",
            f"n = {summary_rows[0][1]} designations"
        ))
    elif not summary_rows:
        cards.append(metric("Average HPSA score", "—", "n = 0 designations"))

    cards.append(metric(
        "Highest HPSA score", highest, f"n = {matched_count} designations"
    ))

    mo.Html(f"""
        <div class="cm-results-heading">
            <h2>Market overview</h2>
            <div class="cm-result-context">
                {selected_filters['county']} · {selected_filters['healthcare_type']}
                · {selected_filters['status']} status
            </div>
        </div>
        <div class="cm-kpi-grid">{''.join(cards)}</div>
    """)
    return


@app.cell
def _(alt, mo, summary_rows):

    chart_data = []

    for _county, _count, _average, _highest in summary_rows:

        chart_data.append({
            "County": _county,
            "Average score": _average,
            "Highest score": _highest,
            "Designations": _count,
            "Score label": f"{_average:.1f} · n = {_count}",
        })

    if chart_data:

        base = alt.Chart(
            alt.Data(values=chart_data)
        ).encode(
            y=alt.Y("County:N", title=None, sort="-x"),
            x=alt.X(
                "Average score:Q",
                title="Average HPSA score",
                scale=alt.Scale(domain=[0, 32])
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
            cornerRadiusEnd=5,
            size=26,
        )

        labels = base.mark_text(
            align="left",
            dx=8,
            fontSize=12,
            font="Arial",
            color="#103B45",
        ).encode(
            text="Score label:N"
        )

        chart = (bars + labels).properties(
            width="container",
            height=max(76, len(chart_data) * 54),
        ).configure_view(
            stroke=None,
        ).configure_axis(
            labelFont="Arial",
            titleFont="Arial",
            labelColor="#526774",
            titleColor="#334F5C",
            domain=False,
            ticks=False,
            gridColor="#E4EBEE",
            labelPadding=8,
            titlePadding=12,
        )

        chart_view = mo.ui.altair_chart(
            chart,
            chart_selection=False,
            legend_selection=False,
        )

    else:

        chart_view = mo.md(
            "No records match. Try loosening one or more filters."
        )

    return (chart_view,)


@app.cell
def _(mo, summary_rows):

    summary_table = []

    for _county, _count, _average, _highest in summary_rows:

        summary_table.append({
            "County": _county,
            "Matching designations": _count,
            "Average HPSA score": _average,
            "Highest HPSA score": _highest,
        })

    if summary_table:

        summary_view = mo.vstack([
            mo.ui.table(summary_table, selection=None),
            mo.md(
                "Sample sizes count designation records, not unique patients."
            ),
        ])

    else:

        summary_view = mo.md("")

    return (summary_view,)


@app.cell
def _(chart_view, mo, panel, score_help, selected_filters, summary_view):
    panel(mo.vstack([
        mo.Html(
            f"<h2>{selected_filters['healthcare_type']} shortage scores by county</h2>"
            '<p class="cm-section-note">Average HPSA score with sample size for each county.</p>'
        ),
        chart_view,
        summary_view,
        mo.Html(f'<p class="cm-section-note"><strong>HPSA score:</strong> {score_help}</p>'),
    ], gap=0.8), "cm-chart-panel")
    return


@app.cell
def _(economic_rows, mo, panel):

    economic_table = []

    for _county, _income, _unemployment, _poverty, _uninsured in economic_rows:

        economic_table.append({
            "County": _county,
            "Median household income": f"${_income:,}",
            "Unemployment": f"{_unemployment:.1f}%",
            "Poverty": f"{_poverty:.1f}%",
            "Uninsured": f"{_uninsured:.1f}%",
        })

    panel(mo.vstack([
        mo.Html(
            '<h2>County economic profile</h2>'
            '<p class="cm-section-note"><strong>County-wide data</strong> · Census ACS 2020 to 2024</p>'
        ),
        mo.ui.table(economic_table, selection=None),
        mo.md(
            "These indicators are not specific to pediatric or other target populations. "
            "Indicator denominators vary."
        ),
    ], gap=0.65), "cm-table-panel")

    return


@app.cell
def _(comparison_rows, fte_result, market_facts, mo, panel, selected_filters, status_rows, summary_rows):

    facts = market_facts(selected_filters, summary_rows, status_rows, fte_result, comparison_rows)

    fact_views = [
        mo.Html('<h2>AI market interpretation</h2><p class="cm-section-note">Verified database facts</p>'),
        mo.md(facts["summary"]),
        mo.md(facts["status_breakdown"]),
        mo.md(facts["fte"]),
        mo.md(facts["county_note"]),
    ]

    if facts["population_caveat"]:
        fact_views.append(mo.callout(mo.md(facts["population_caveat"]), kind="warn"))

    if facts["advisory"]:
        fact_views.append(mo.callout(mo.md(facts["advisory"]), kind="warn"))

    fact_views.extend([
        mo.Html('<h3>Compare current healthcare opportunities</h3>'),
        mo.md(facts["comparison_note"]),
        mo.md(facts["comparison"]),
    ])
    panel(mo.vstack(fact_views, gap=0.55), "cm-insights")

    return


@app.cell
def _(matched_count, mo, panel, selected_filters):

    insight_button = mo.ui.run_button(
        label="Generate AI market interpretation",
        kind="success",
        disabled=matched_count == 0,
    )

    if matched_count == 0:
        insight_controls = mo.md(
            "No matches. Adjust your search filters to try again. No AI interpretation was requested."
        )
    else:
        insight_controls = mo.vstack([
            mo.md(
                f"Generate a qualitative interpretation of the verified "
                f"{selected_filters['healthcare_type']} search results."
            ),
            insight_button,
        ])

    panel(insight_controls, "cm-insight-action")

    return (insight_button,)


@app.cell
def _(
    ai_unavailable,
    comparison_rows,
    economic_rows,
    fte_result,
    insight_button,
    interpret_market,
    matched_count,
    mo,
    panel,
    selected_filters,
    status_rows,
    summary_rows,
):

    mo.stop(matched_count == 0)
    mo.stop(not insight_button.value)

    try:

        interpretation = interpret_market(
            selected_filters,
            summary_rows,
            economic_rows,
            status_rows,
            fte_result,
            comparison_rows,
        )
        interpretation_view = mo.md(interpretation)

    except Exception:
        # Preserve the verified SQL output even when the AI provider fails.
        interpretation_view = mo.md(ai_unavailable)

    panel(mo.vstack([
        mo.Html('<h3>AI-generated interpretation</h3>'),
        interpretation_view,
    ], gap=0.55), "cm-ai-output")

    return


@app.cell
def _(match_rows, matched_count, mo, panel, review_help):

    results = []
    has_under_review = False

    for (
        _county, _title, _kind, _score,
        _state, _population, _shortage, _hpsa_id
    ) in match_rows:

        if _state == "Proposed For Withdrawal":

            _state = "Proposed For Withdrawal — under review"
            has_under_review = True

        results.append({
            "County": _county,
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
            selection=None,
        )

    else:

        result_view = mo.md(
            "No matching designations. Try loosening your filters."
        )

    result_views = [
        mo.Html(
            '<h2>Matching designations</h2>'
            f'<p class="cm-section-note">Showing {len(results)} of {matched_count} matches.</p>'
        ),
        result_view,
    ]
    if has_under_review:
        result_views.append(mo.Html(
            f'<p class="cm-section-note"><strong>Under review:</strong> {review_help}</p>'
        ))
    result_views.append(mo.md(
        "Blank provider shortage values indicate missing or uncertain information."
    ))
    panel(mo.vstack(result_views, gap=0.65), "cm-table-panel")

    return


@app.cell
def _(mo):
    source_note = mo.md("""
    **Sources:** [HRSA HPSA data](https://data.hrsa.gov/data/download?titleFilter=Shortage+Areas)
    (downloaded December 6 and 14, 2026) · Census ACS 2020 to 2024.

    Economic indicators describe whole counties and are not specific to
    pediatric or other target populations. Shortage designations may cover
    smaller areas, populations or facilities.

    Designation populations can overlap. CareMarket supports
    preliminary market research rather than predicting business success.
    """)
    mo.Html(f"""
        <footer class="cm-footer">
            <div class="cm-footer-title">CareMarket: Data sources and limitations</div>
            {source_note}
        </footer>
    """)
    return


if __name__ == "__main__":
    app.run()
