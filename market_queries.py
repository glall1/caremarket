"""Read-only SQL queries shared by the notebook and verification tests."""

import duckdb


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
            "SELECT COUNT(*) FROM healthcare_shortages AS h" + filters,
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

        status_rows = con.execute("""
            SELECT h.status, COUNT(*)
        """ + joined + """
            GROUP BY h.status
            ORDER BY h.status
        """, params).fetchall()

        status_total = 0
        for status_name, status_count in status_rows:
            status_total += status_count

        if status_total != after:
            raise ValueError("Status counts do not match the search results.")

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

    return after, summary, matches, economic, status_rows

