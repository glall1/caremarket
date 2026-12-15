"""Independently check the Broward dental dashboard results."""

import csv
from pathlib import Path

from market_queries import search_market


def main():
    # Python calculation: read the same cleaned data without using SQL.
    data_dir = Path(__file__).resolve().parent / "db" / "data"
    county_names = {}
    with (data_dir / "county_demographics.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            county_names[row["county_fips"]] = row["county_name"]

    scores = []
    counties = set()
    status_counts = {}
    with (data_dir / "healthcare_shortages.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            county = county_names[row["county_fips"]]
            if (
                county == "Broward"
                and row["healthcare_type"] == "Dental"
                and row["status_group"] == "Current"
                and row["hpsa_score"] != ""
                and int(row["hpsa_score"]) >= 0
            ):
                scores.append(int(row["hpsa_score"]))
                counties.add(county)
                status = row["status"]
                status_counts[status] = status_counts.get(status, 0) + 1

    assert scores, "Expected matching Broward dental records."
    python_result = (
        len(scores),
        len(counties),
        round(sum(scores) / len(scores), 1),
        max(scores),
        status_counts,
    )

    # SQL calculation: call the actual notebook's read-only query.
    total, summary, _, _, status_rows = search_market(
        "Broward", "Dental", "All types", "Current", 0
    )
    assert len(summary) == 1, "Expected one matching SQL county."
    sql_result = (
        total,
        len(summary),
        float(summary[0][2]),
        summary[0][3],
        dict(status_rows),
    )

    print("CareMarket independent numerical verification")
    print("Filters: Broward | Dental | All types | Current | Minimum score 0")
    print("Python scores:", scores)
    print("Python score total:", sum(scores))
    for label, python_value, sql_value in zip(
        ["Matching designations", "Matching counties", "Average HPSA score",
         "Highest HPSA score", "Original status counts"],
        python_result,
        sql_result,
    ):
        print(f"{label}: Python={python_value} | SQL={sql_value}")

    assert python_result == sql_result, "Python and SQL results do not match."
    print("PASS: Independent Python and SQL results match.")


if __name__ == "__main__":
    main()
