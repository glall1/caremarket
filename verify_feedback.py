"""Verify the external-testing enhancements with real SQL and live or simulated AI."""

import csv
from datetime import datetime
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

from ai_helpers import (
    extract_filters, interpret_market, market_facts,
    UNSUPPORTED_SERVICE_MESSAGE,
)
from market_queries import market_details, search_market


def simulated_ai(instructions, message, structured=False):
    """Explicit test fixtures; these are not live model responses."""
    if "Convert the business idea" in instructions:
        idea = message.lower()
        county = "All counties"
        for name in ["Broward", "Miami-Dade", "Palm Beach"]:
            if name.lower() in idea:
                county = name
        care = None
        explanation = ""
        unsupported = False
        populations = []
        if "physical therapy" in idea:
            unsupported = True
        elif "orthodontics" in idea or "dental" in idea:
            care = "Dental"
            explanation = "Orthodontic services fall under Dental because they focus on oral healthcare."
            if "orthodontics" not in idea:
                explanation = "A dental clinic falls under Dental because it provides oral healthcare."
        elif "therapy" in idea:
            care = "Mental Health"
            explanation = "Telehealth therapy falls under Mental Health because the service is psychological care."
        elif "family medicine" in idea:
            care = "Primary Care"
            explanation = "Family medicine falls under Primary Care because it provides general medical care."
        for population in ["pediatric", "teens"]:
            if population in idea:
                populations.append(population)
        return json.dumps({
            "county": county, "healthcare_type": care,
            "designation_type": "All types", "minimum_score": 0,
            "unsupported_populations": populations,
            "unsupported_service": unsupported, "mapping_explanation": explanation,
        })

    data = json.loads(message)
    review = False
    for row in data["designation_status_breakdown"]:
        if row["status"] == "Proposed For Withdrawal" and row["count"] > 0:
            review = True
    paragraph = (
        "The displayed shortage designations and recorded provider shortage "
        "may warrant further investigation. County economic indicators provide "
        "context but do not establish local demand."
    )
    if review:
        paragraph += " Some designations are proposed for withdrawal and require status verification."
    alternative = None
    for care in data["eligible_alternatives"]:
        if alternative is None:
            alternative = care
    return json.dumps({
        "interpretation": paragraph,
        "next_steps": ["Verify provider availability and current designation status with HRSA."],
        "alternative_care_type": alternative,
    })


def assert_comparison(county, comparison):
    """Independently sum the source CSV records without SQL."""
    county_codes = {"Broward": "12011", "Miami-Dade": "12086", "Palm Beach": "12099"}
    totals = {}
    for care in ["Primary Care", "Dental", "Mental Health"]:
        totals[care] = [0, 0, None, 0]
    with Path("db/data/healthcare_shortages.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["status_group"] != "Current":
                continue
            if county != "All counties" and row["county_fips"] != county_codes[county]:
                continue
            values = totals[row["healthcare_type"]]
            values[0] += 1
            if row["status"] == "Proposed For Withdrawal":
                values[1] += 1
            if not row["provider_shortage_fte"].strip():
                values[3] += 1
            else:
                if values[2] is None:
                    values[2] = 0.0
                values[2] += float(row["provider_shortage_fte"])
    assert len(comparison) == 3, "Expected every supported care type."
    for care, count, under_review, shortage, missing in comparison:
        expected = totals[care]
        assert [count, under_review, missing] == [expected[0], expected[1], expected[3]]
        if expected[2] is None:
            assert shortage is None
        else:
            assert math.isclose(shortage, expected[2], abs_tol=1e-8)


def load_search(filters):
    filters["status"] = "Current"
    args = (
        filters["county"], filters["healthcare_type"],
        filters["designation_type"], filters["status"], filters["minimum_score"],
    )
    total, summary, _, economics, status = search_market(*args)
    fte, comparison = market_details(*args)
    facts = market_facts(filters, summary, status, fte, comparison)
    return total, summary, economics, status, fte, comparison, facts


def pediatric():
    filters = extract_filters("Pediatric orthodontics practice in Broward")
    assert filters["healthcare_type"] == "Dental" and filters["county"] == "Broward"
    assert not filters["unsupported_service"] and filters["mapping_explanation"]
    assert "pediatric" in str(filters["unsupported_populations"]).lower()
    total, summary, _, _, fte, _, facts = load_search(filters)
    assert total == 12 and summary[0][2:] == (17.8, 25)
    assert "pediatric" in facts["population_caveat"].lower()
    assert fte[0] == 12 and math.isclose(fte[1], 106.0103) and fte[2] == 3
    return str(filters) + "\n" + facts["population_caveat"] + "\n" + facts["fte"]


def unsupported():
    filters = extract_filters("Physical therapy clinic in Miami-Dade")
    assert filters["county"] == "Miami-Dade"
    assert filters["unsupported_service"] and filters["healthcare_type"] is None
    return str(filters) + "\n" + UNSUPPORTED_SERVICE_MESSAGE


def alternatives():
    filters = extract_filters("Dental clinic in Broward")
    assert filters["healthcare_type"] == "Dental" and not filters["unsupported_service"]
    total, summary, economics, status, fte, comparison, facts = load_search(filters)
    assert (total, len(summary), summary[0][2], summary[0][3]) == (12, 1, 17.8, 25)
    assert_comparison("Broward", comparison)
    for care, count, _, _, _ in comparison:
        assert f"| {care} | {count} |" in facts["comparison"]
    assert "HPSA" not in facts["comparison"]
    result = interpret_market(filters, summary, economics, status, fte, comparison)
    assert result and "**Next research steps**" in result
    # Alternatives can only be introduced by the validated structured field.
    assert result.count("**Alternative to research:**") <= 1
    if "**Alternative to research:**" in result:
        alternative_text = result.split("**Alternative to research:** ", 1)[1]
        assert any_valid_alternative(alternative_text, comparison, filters["healthcare_type"])
    return facts["fte"] + "\n\n" + facts["comparison"] + "\n\n" + result


def any_valid_alternative(text, comparison, selected):
    for care, count, _, _, _ in comparison:
        if care != selected and count > 0 and text.startswith(care + " may be worth exploring"):
            return True
    return False


def additional_mappings():
    telehealth = extract_filters("Telehealth therapy for teens")
    concierge = extract_filters("Concierge family medicine")
    assert telehealth["healthcare_type"] == "Mental Health"
    assert "teens" in telehealth["unsupported_populations"]
    assert concierge["healthcare_type"] == "Primary Care"
    return str(telehealth) + "\n" + str(concierge)


def sql_only():
    for county in ["Broward", "Miami-Dade", "Palm Beach", "All counties"]:
        _, comparison = market_details(county, "Dental", "All types", "Current", 0)
        assert_comparison(county, comparison)
        # County comparison must not change with the original search filters.
        _, historical = market_details(county, "Mental Health", "Facility", "Historical", 26)
        assert comparison == historical

    fte, comparison = market_details("Broward", "Dental", "All types", "Current", 0)
    assert fte[0] == 12 and math.isclose(fte[1], 106.0103) and fte[2] == 3
    empty, _ = market_details("Palm Beach", "Mental Health", "All types", "Current", 26)
    assert empty == (0, None, 0), "Empty matches must not appear as zero shortage."
    return "Independent CSV and SQL comparison agrees for every county and all counties. Broward: " + str(comparison)


def safety_guards():
    filters = {
        "county": "Broward", "healthcare_type": "Dental", "designation_type": "All types",
        "minimum_score": 0, "unsupported_populations": [],
    }
    _, summary, economics, status, fte, comparison, _ = load_search(filters)
    invalid = [
        {"interpretation": "There are 12 records. Demand is unproven.",
         "next_steps": ["Verify status."], "alternative_care_type": None},
        {"interpretation": "The shortage deserves research. Demand is unproven.",
         "next_steps": ["Verify status."], "alternative_care_type": "Pharmacy"},
        {"interpretation": "Primary Care deserves research. Mental Health may be useful.",
         "next_steps": ["Verify status."], "alternative_care_type": "Primary Care"},
    ]
    for response in invalid:
        with patch("ai_helpers.ask_ai", return_value=json.dumps(response)):
            try:
                interpret_market(filters, summary, economics, status, fte, comparison)
            except RuntimeError:
                continue
            raise AssertionError("Invalid AI output was accepted.")
    valid = {
        "interpretation": "The recorded shortages merit research. Local demand remains unproven.",
        "next_steps": ["Verify local provider availability."],
        "alternative_care_type": "Primary Care",
    }
    # First reply is deliberately incomplete, then the model returns valid
    # JSON with a Markdown wrapper. Only the validated retry may be displayed.
    with patch("ai_helpers.ask_ai", side_effect=[
        '{"interpretation":',
        "Here is the JSON:\n```json\n" + json.dumps(valid) + "\n```",
    ]) as retried:
        output = interpret_market(filters, summary, economics, status, fte, comparison)
        assert retried.call_count == 2
        assert "Primary Care may be worth exploring" in output
    with patch("ai_helpers.ask_ai", return_value='{"interpretation":') as malformed:
        try:
            interpret_market(filters, summary, economics, status, fte, comparison)
        except RuntimeError as error:
            assert "could not be read" in str(error)
            assert malformed.call_count == 2
        else:
            raise AssertionError("Repeated malformed AI output was accepted.")
    return ("Rejected numeric prose, out-of-scope alternatives and extra named alternatives. "
            "Recovered from malformed JSON with one validated retry; rejected repeated malformed JSON.")


def main():
    simulated = "--mock" in sys.argv
    mode = "SIMULATED AI (fixtures; not a live model)" if simulated else "LIVE OpenRouter"
    lines = [
        "## External tester enhancements verification: " +
        datetime.now().astimezone().isoformat(timespec="seconds"),
        "Mode: " + mode + ". All SQL uses the real cleaned dataset.",
    ]
    tests = [
        ("A. Pediatric orthodontics practice in Broward", pediatric),
        ("B. Physical therapy clinic in Miami-Dade", unsupported),
        ("C. Dental clinic in Broward", alternatives),
        ("Additional detailed mapping examples", additional_mappings),
        ("Independent comparison and missing FTE checks", sql_only),
        ("Invalid model response guards (simulated)", safety_guards),
    ]
    passed = 0
    for label, test in tests:
        lines.append("### " + label)
        try:
            if simulated:
                with patch("ai_helpers.ask_ai", side_effect=simulated_ai):
                    result = test()
            else:
                result = test()
            lines.append(result)
            lines.append("**PASS**")
            passed += 1
        except (AssertionError, RuntimeError, ValueError) as error:
            lines.append("**FAIL:** " + str(error))
    lines.append(f"**Total: {passed}/{len(tests)} passed.**")
    report = "\n\n".join(lines) + "\n"
    print(report)
    with Path("AI-verification.md").open("a", encoding="utf-8") as file:
        file.write("\n" + report)
    if passed != len(tests):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
