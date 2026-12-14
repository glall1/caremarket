import csv
from pathlib import Path
import shapefile

raw = Path("db/raw")
data = Path("db/data")

counties = {
    "12086": "Miami-Dade",
    "12011": "Broward",
    "12099": "Palm Beach",
}

disciplines = {
    "PC": "Primary Care",
    "DH": "Dental",
    "MH": "Mental Health",
}

status_groups = {
    "Designated": "Current",
    "Proposed For Withdrawal": "Current",
    "Withdrawn": "Historical",
}

records = {}


def number(value):
    if value is None or str(value).strip() == "":
        return None
    return float(str(value).replace(",", "").replace("%", ""))


def add_record(hpsa_id, name, care, kind, code, score, status,
               fips, population, shortage, source):

    key = (care, str(hpsa_id).strip(), fips)

    record = {
        "hpsa_id": key[1],
        "designation_name": name.strip(),
        "healthcare_type": care,
        "designation_type": kind.strip(),
        "hpsa_type_code": code.strip(),
        "hpsa_score": int(number(score)),
        "status": status.strip(),
        "status_group": status_groups[status.strip()],
        "county_fips": fips,
        "designation_population": number(population),
        "provider_shortage_fte": number(shortage),
        "source": source,
    }

    if key in records:
        for field in [
            "designation_name",
            "designation_type",
            "hpsa_type_code",
            "hpsa_score",
            "status",
            "designation_population",
        ]:
            if records[key][field] != record[field]:
                raise ValueError(
                    f"Conflicting records for {key}: {field}"
                )
        return False

    records[key] = record
    return True


# Process original HRSA datasets and supplementary facilities.

for abbreviation, care in disciplines.items():

    total = 0
    outside = 0
    duplicates = 0
    before = len(records)

    with (raw / f"BCD_HPSA_FCT_DET_{abbreviation}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as file:

        for row in csv.DictReader(file):

            total += 1
            fips = row["Common State County FIPS Code"].strip().zfill(5)

            if fips not in counties:
                outside += 1
                continue

            if fips != row[
                "State and County Federal Information Processing Standard Code"
            ].strip().zfill(5):
                raise ValueError("County FIPS fields disagree")

            added = add_record(
                row["HPSA ID"],
                row["HPSA Name"],
                care,
                row["Designation Type"],
                row["HPSA Type Code"],
                row["HPSA Score"],
                row["HPSA Status"],
                fips,
                row["HPSA Designation Population"],
                row["HPSA Shortage"],
                "HRSA detailed CSV",
            )

            if not added:
                duplicates += 1

    original = len(records) - before

    facility_total = 0
    facility_outside = 0
    overlaps = 0
    ambiguous_zeros = 0

    path = raw / f"HPSA_PNT{abbreviation}_SHP_DET_CUR_VX.dbf"

    with shapefile.Reader(dbf=str(path), encoding="utf-8") as reader:

        for item in reader.iterRecords():

            facility_total += 1
            row = item.as_dict()
            fips = str(row["CStCntFips"]).strip().zfill(5)

            if fips not in counties:
                facility_outside += 1
                continue

            if fips != str(row["StCntFips"]).strip().zfill(5):
                raise ValueError("Facility FIPS fields disagree")

            shortage = number(row["HpsShtg"])

            # DBF zeros may represent missing shortage values.
            zero = shortage == 0

            if zero:
                shortage = None

            added = add_record(
                str(row["HpsSrcID"]),
                row["HpsNM"],
                care,
                row["HpsTypDes"],
                row["HpsTypCD"],
                row["HpsScore"],
                row["HpsStatDes"],
                fips,
                row["HpsDgnPp"],
                shortage,
                "HRSA facility DBF",
            )

            if not added:
                overlaps += 1
            elif zero:
                ambiguous_zeros += 1

    combined = len(records) - before

    print(f"\n{care}")
    print(f"Original CSV rows: {total}")
    print(f"Outside selected counties: {outside}")
    print(f"Repeated CSV rows: {duplicates}")
    print(f"Original retained: {original}")
    print(f"Facility file rows: {facility_total}")
    print(f"Facilities outside selected counties: {facility_outside}")
    print(f"Overlapping designations: {overlaps}")
    print(f"New facilities: {combined - original}")
    print(f"Uncertain facility shortage zeros: {ambiguous_zeros}")
    print(f"Combined retained: {combined}")


# Process Census demographics.

census_files = {
    "12086": "ACSDP5Y2024.DP03-2026-12-06T233125.csv",
    "12011": "ACSDP5Y2024.DP03-2026-12-13T155954.csv",
    "12099": "ACSDP5Y2024.DP03-2026-12-13T155940.csv",
}

demographics = []

for fips, filename in census_files.items():

    county = counties[fips]
    prefix = county + " County, Florida"

    record = {
        "county_fips": fips,
        "county_name": county,
    }

    with (raw / filename).open(
        encoding="utf-8-sig", newline=""
    ) as file:

        for row in csv.DictReader(file):

            label = row["Label (Grouping)"].strip()

            if label == "Median household income (dollars)":
                record["median_household_income"] = int(
                    number(row[prefix + "!!Estimate"])
                )

            elif label == "Unemployment Rate":
                record["unemployment_rate"] = number(
                    row[prefix + "!!Percent"]
                )

            elif label == "All people":
                record["poverty_rate"] = number(
                    row[prefix + "!!Percent"]
                )

            elif (
                label == "No health insurance coverage"
                and "uninsured_rate" not in record
            ):
                record["uninsured_rate"] = number(
                    row[prefix + "!!Percent"]
                )

    if len(record) != 6:
        raise ValueError(f"Missing Census indicator for {county}")

    demographics.append(record)


# Save cleaned datasets.

def save_csv(filename, rows):

    with (data / filename).open(
        "w", encoding="utf-8", newline=""
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)


shortages = list(records.values())
counts = {}
missing_shortage = 0

for row in shortages:

    key = row["status"]
    counts[key] = counts.get(key, 0) + 1

    if row["provider_shortage_fte"] is None:
        missing_shortage += 1

print("\nStatus counts:", counts)
print("Total shortage records:", len(shortages))
print("Missing/uncertain provider shortage values:", missing_shortage)
print("County demographics:", len(demographics))

for row in demographics:
    print(row)

data.mkdir(exist_ok=True)

save_csv("healthcare_shortages.csv", shortages)
save_csv("county_demographics.csv", demographics)

print("Both clean CSV files saved.")