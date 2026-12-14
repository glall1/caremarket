import csv
import duckdb
from pathlib import Path

database = Path("db/database.duckdb")
con = duckdb.connect(str(database))

con.execute("BEGIN TRANSACTION")

con.execute("DROP TABLE IF EXISTS healthcare_shortages")
con.execute("DROP TABLE IF EXISTS county_demographics")

# Create the county demographics table.

con.execute("""
    CREATE TABLE county_demographics (
        county_fips VARCHAR PRIMARY KEY,
        county_name VARCHAR NOT NULL,
        median_household_income INTEGER,
        unemployment_rate DOUBLE,
        poverty_rate DOUBLE,
        uninsured_rate DOUBLE
    )
""")

# Create the healthcare shortages table.

con.execute("""
    CREATE TABLE healthcare_shortages (
        hpsa_id VARCHAR,
        designation_name VARCHAR NOT NULL,
        healthcare_type VARCHAR NOT NULL,
        designation_type VARCHAR,
        hpsa_type_code VARCHAR,
        hpsa_score INTEGER,
        status VARCHAR NOT NULL,
        status_group VARCHAR NOT NULL,
        county_fips VARCHAR,
        designation_population DOUBLE,
        provider_shortage_fte DOUBLE,
        source VARCHAR,
        PRIMARY KEY (healthcare_type, hpsa_id, county_fips),
        FOREIGN KEY (county_fips)
            REFERENCES county_demographics(county_fips)
    )
""")

# Load county demographics.

with open(
    "db/data/county_demographics.csv",
    encoding="utf-8",
    newline=""
) as file:

    for row in csv.DictReader(file):

        con.execute("""
            INSERT INTO county_demographics
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            row["county_fips"],
            row["county_name"],
            int(row["median_household_income"]),
            float(row["unemployment_rate"]),
            float(row["poverty_rate"]),
            float(row["uninsured_rate"]),
        ])

# Preserve missing numeric values.

def optional_number(value):
    if value == "":
        return None
    return float(value)

# Load healthcare shortage designations.

with open(
    "db/data/healthcare_shortages.csv",
    encoding="utf-8",
    newline=""
) as file:

    for row in csv.DictReader(file):

        con.execute("""
            INSERT INTO healthcare_shortages
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            row["hpsa_id"],
            row["designation_name"],
            row["healthcare_type"],
            row["designation_type"],
            row["hpsa_type_code"],
            int(row["hpsa_score"]),
            row["status"],
            row["status_group"],
            row["county_fips"],
            optional_number(row["designation_population"]),
            optional_number(row["provider_shortage_fte"]),
            row["source"],
        ])

# Verify both tables before joining.

county_count = con.execute("""
    SELECT COUNT(*) FROM county_demographics
""").fetchone()[0]

shortage_count = con.execute("""
    SELECT COUNT(*) FROM healthcare_shortages
""").fetchone()[0]

print("CareMarket Database Verification")
print("--------------------------------")
print("County records:", county_count)
print("Healthcare shortage records:", shortage_count)

# Verify the relationship between the two tables.

joined_count = con.execute("""
    SELECT COUNT(*)
    FROM healthcare_shortages AS h
    JOIN county_demographics AS c
        ON h.county_fips = c.county_fips
""").fetchone()[0]

print("Records after join:", joined_count)

assert county_count == 3
assert shortage_count == 220
assert joined_count == shortage_count

# Verify designation status.

print("\nDesignation status:")
print(con.execute("""
    SELECT status_group, COUNT(*) AS designations
    FROM healthcare_shortages
    GROUP BY status_group
    ORDER BY status_group
""").fetchall())

# Verify healthcare types.

print("\nHealthcare types:")
print(con.execute("""
    SELECT healthcare_type, COUNT(*) AS designations
    FROM healthcare_shortages
    GROUP BY healthcare_type
    ORDER BY healthcare_type
""").fetchall())

con.execute("COMMIT")
con.close()

print("\nAll database verification checks passed.")
print("CareMarket database successfully created.")
