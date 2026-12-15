import sys
"""Run CareMarket's four acceptance tests using its real SQL and AI helpers."""

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from ai_helpers import extract_filters, interpret_market, market_facts
from market_queries import market_details, search_market

# Expected values were independently checked against the cleaned data.
cases = [
    {
        "name": "A. Pediatric dental clinic in Broward",
        "idea": "I want to open a pediatric dental clinic in Broward.",
        "county": "Broward", "care": "Dental", "minimum": 0,
        "count": 12, "average": 17.8, "highest": 25,
        "designated": 3, "review": 9, "population": True,
    },
    {
        "name": "B. Dental clinic in Miami-Dade",
        "idea": "I want to open a dental clinic in Miami-Dade.",
        "county": "Miami-Dade", "care": "Dental", "minimum": 0,
        "count": 32, "average": 18.4, "highest": 25,
        "designated": 18, "review": 14, "population": False,
    },
    {
        "name": "C. Palm Beach mental health, minimum score 26 (manual)",
        "idea": "",
        "county": "Palm Beach", "care": "Mental Health", "minimum": 26,
        "count": 0, "average": None, "highest": None,
        "designated": 0, "review": 0, "population": False,
    },
    {
        "name": "D. Palm Beach mental health, minimum score 0 (manual)",
        "idea": "",
        "county": "Palm Beach", "care": "Mental Health", "minimum": 0,
        "count": 6, "average": 19.5, "highest": 22,
        "designated": 6, "review": 0, "population": False,
    },
]

simulated = "--mock" in sys.argv
if simulated:
    from verify_feedback import simulated_ai
    patch("ai_helpers.ask_ai", side_effect=simulated_ai).start()

case_args = []
for argument in sys.argv[1:]:
    if argument != "--mock":
        case_args.append(argument)

if case_args:
    selected_case = case_args[0].upper()
    cases = [case for case in cases if case["name"].startswith(selected_case + ".")]

log_path = Path("AI-verification.md")
lines = [
    "\n## Retest run — " + datetime.now().astimezone().isoformat(timespec="seconds"),
    ("Real database; simulated AI fixtures (not live OpenRouter)." if simulated else
     "Live database; OpenRouter for tests with matches. Manual filters for C and D."),
    "SQL numbers and caveats are fixed text; AI prose is logged separately.",
]
passed = 0

for case in cases:
    lines.append("\n### " + case["name"])
    checks = {}

    try:
        if case["idea"]:
            filters = extract_filters(case["idea"])
        else:
            filters = {
                "county": case["county"],
                "healthcare_type": case["care"],
                "designation_type": "All types",
                "minimum_score": case["minimum"],
                "unsupported_populations": [],
            }

        filters["status"] = "Current"
        lines.append("Filters: " + str(filters))
        checks["Correct filters"] = (
            filters["county"] == case["county"]
            and filters["healthcare_type"] == case["care"]
            and filters["designation_type"] == "All types"
            and filters["minimum_score"] == case["minimum"]
        )

        total, summary, matches, economics, status_rows = search_market(
            filters["county"],
            filters["healthcare_type"],
            filters["designation_type"],
            filters["status"],
            filters["minimum_score"],
        )
        lines.append("SQL county summary: " + str(summary))
        lines.append("SQL status counts: " + str(status_rows))

        average = None
        highest = None
        if len(summary) == 1:
            average = summary[0][2]
            highest = summary[0][3]
        statuses = dict(status_rows)
        checks["Four numerical benchmarks"] = (
            total == case["count"]
            and len(summary) == (1 if case["count"] else 0)
            and average == case["average"]
            and highest == case["highest"]
        )
        checks["Status counts"] = (
            statuses.get("Designated", 0) == case["designated"]
            and statuses.get("Proposed For Withdrawal", 0) == case["review"]
            and statuses.get("Withdrawn", 0) == 0
        )

        fte, comparison = market_details(
            filters["county"], filters["healthcare_type"], filters["designation_type"],
            filters["status"], filters["minimum_score"],
        )
        facts = market_facts(filters, summary, status_rows, fte, comparison)
        lines.append("\n**Fixed database text:**")
        for key in ["summary", "status_breakdown", "fte", "comparison", "county_note", "population_caveat", "advisory"]:
            if facts[key]:
                lines.append(facts[key])

        checks["County-wide caveat"] = (
            "whole county" in facts["county_note"]
            and "not pediatric" in facts["county_note"]
        )
        checks["Conditional population caveat"] = (
            bool(facts["population_caveat"]) == case["population"]
        )
        if case["population"]:
            checks["Pediatric population named"] = (
                "pediatric" in facts["population_caveat"].lower()
                or "children" in facts["population_caveat"].lower()
            )
        checks["Conditional withdrawal advisory"] = (
            bool(facts["advisory"]) == (case["review"] > 0)
        )
        if case["review"] > 0:
            checks["Advisory count and date"] = (
                f'{case["review"]} of {case["count"]}' in facts["advisory"]
                and "July 1, 2027" in facts["advisory"]
            )

        if total == 0:
            # This mock raises if the no-result guard tries to contact the AI.
            with patch("ai_helpers.ask_ai", side_effect=AssertionError("Unexpected AI request")) as blocked_ai:
                interpretation = interpret_market(filters, summary, economics, status_rows, fte, comparison)
                checks["No AI call on zero results"] = (
                    interpretation is None and not blocked_ai.called
                )
            checks["Clear no-match message"] = "No matches" in facts["summary"]
            lines.append("\n**AI interpretation:** Not requested (no matches).")
        else:
            interpretation = interpret_market(filters, summary, economics, status_rows, fte, comparison)
            lines.append("\n**AI interpretation and next steps (see mode above):**")
            lines.append(interpretation or "(Empty)")
            # The helper validates sentence count, number-free text and steps.
            checks["AI response format"] = bool(
                interpretation and "**Next research steps**" in interpretation
            )

    except (RuntimeError, ValueError, AssertionError) as error:
        checks["Test completed"] = False
        lines.append("Error: " + str(error))

    case_pass = bool(checks) and all(checks.values())
    if case_pass:
        passed += 1

    lines.append("\n**Automated result: " + ("PASS" if case_pass else "FAIL") + "**")
    for name, result in checks.items():
        lines.append("- " + ("PASS" if result else "FAIL") + ": " + name)

    print(case["name"] + ": " + ("PASS" if case_pass else "FAIL"))

lines.append(f"\n**Automated total: {passed} of {len(cases)} passed.**")
lines.append(
    "Qualitative claims and proposed research steps still require human review; "
    "passing automated checks does not establish business viability or validate "
    "every factual implication of AI prose. Review the output above and the live UI before redesign."
)

report = "\n\n".join(lines) + "\n"
with log_path.open("a", encoding="utf-8") as file:
    file.write(report)

print(report)
print("Saved verification results to", log_path)
if passed != len(cases):
    raise SystemExit(1)
