
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "cleaned_customer_dataset.csv"
)

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "data_quality_scorecard.xlsx"


# --------------------------------------------------
# 2. LOAD CLEANED DATA
# --------------------------------------------------

print("=" * 50)
print("       DATA QUALITY SCORECARD")
print("=" * 50)

df = pd.read_csv(
    INPUT_FILE,
    dtype={
        "customer_id": "string",
        "phone": "string"
    }
)

total_records = len(df)

if total_records == 0:
    raise ValueError("Cleaned dataset contains no records.")

print(f"\nTotal customer records: {total_records}")


# --------------------------------------------------
# 3. COMPLETENESS SCORE
# --------------------------------------------------

print("\n1. COMPLETENESS")

required_columns = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "city",
    "state"
]

complete_cells = df[required_columns].notna().sum().sum()

total_required_cells = (
    total_records * len(required_columns)
)

completeness_score = (
    complete_cells / total_required_cells
) * 100

print(f"Completeness Score: {completeness_score:.2f}%")


# --------------------------------------------------
# 4. VALIDITY SCORE
# --------------------------------------------------

print("\n2. VALIDITY")

email_pattern = (
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

phone_pattern = r"^[6-9]\d{9}$"

valid_emails = df["email"].str.fullmatch(
    email_pattern,
    na=False
).sum()

valid_phones = df["phone"].str.fullmatch(
    phone_pattern,
    na=False
).sum()

total_validations = total_records * 2

valid_values = valid_emails + valid_phones

validity_score = (
    valid_values / total_validations
) * 100

print(f"Valid email records: {valid_emails}")
print(f"Valid phone records: {valid_phones}")
print(f"Validity Score: {validity_score:.2f}%")


# --------------------------------------------------
# 5. UNIQUENESS SCORE
# --------------------------------------------------

print("\n3. UNIQUENESS")

unique_customer_ids = df["customer_id"].nunique()

uniqueness_score = (
    unique_customer_ids / total_records
) * 100

print(f"Unique customer IDs: {unique_customer_ids}")
print(f"Uniqueness Score: {uniqueness_score:.2f}%")


# --------------------------------------------------
# 6. CONSISTENCY SCORE
# --------------------------------------------------

print("\n4. CONSISTENCY")

# Check city formatting
city_values = df["city"].dropna().astype(str)

valid_cities = city_values[
    city_values == city_values.str.strip().str.title()
].count()

# Check customer status values
valid_status_values = [
    "Active",
    "Inactive",
    "Pending"
]

valid_statuses = df["customer_status"].dropna().isin(
    valid_status_values
).sum()

# Calculate total checks
city_count = df["city"].notna().sum()
status_count = df["customer_status"].notna().sum()

total_consistency_checks = city_count + status_count

passed_consistency_checks = (
    valid_cities + valid_statuses
)

consistency_score = (
    passed_consistency_checks / total_consistency_checks
) * 100 if total_consistency_checks else 0

print(f"Consistent city records: {valid_cities}")
print(f"Valid customer statuses: {valid_statuses}")
print(f"Consistency Score: {consistency_score:.2f}%")


# --------------------------------------------------
# 7. OVERALL DATA QUALITY SCORE
# --------------------------------------------------

print("\n5. OVERALL DATA QUALITY")

overall_score = (
    completeness_score
    + validity_score
    + uniqueness_score
    + consistency_score
) / 4

print(f"Overall Data Quality Score: {overall_score:.2f}%")


# --------------------------------------------------
# 8. CREATE SCORECARD
# --------------------------------------------------

scorecard = pd.DataFrame({
    "Quality_Dimension": [
        "Completeness",
        "Validity",
        "Uniqueness",
        "Consistency",
        "Overall Quality"
    ],
    "Score_Percentage": [
        round(completeness_score, 2),
        round(validity_score, 2),
        round(uniqueness_score, 2),
        round(consistency_score, 2),
        round(overall_score, 2)
    ]
})


# --------------------------------------------------
# 9. EXPORT TO EXCEL
# --------------------------------------------------

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:

    scorecard.to_excel(
        writer,
        sheet_name="Quality Scorecard",
        index=False
    )

    # Add record-level dataset summary
    summary = pd.DataFrame({
        "Metric": [
            "Total Records",
            "Valid Emails",
            "Valid Phones",
            "Unique Customer IDs"
        ],
        "Value": [
            total_records,
            int(valid_emails),
            int(valid_phones),
            int(unique_customer_ids)
        ]
    })

    summary.to_excel(
        writer,
        sheet_name="Summary",
        index=False
    )


# --------------------------------------------------
# 10. COMPLETION MESSAGE
# --------------------------------------------------

print("\n" + "=" * 50)
print("       SCORECARD GENERATED")
print("=" * 50)

print(f"\nExcel report saved at:\n{OUTPUT_FILE}")
