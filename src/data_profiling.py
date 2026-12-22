
import pandas as pd
import re
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "customer_dataset.csv"

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD CUSTOMER DATA
# --------------------------------------------------

df = pd.read_csv(
    INPUT_FILE,
    dtype={"phone": "string"}
)

print("\n======================================")
print("       CUSTOMER DATA PROFILING")
print("======================================")

print(f"\nTotal records: {len(df)}")
print(f"Total columns: {len(df.columns)}")


# --------------------------------------------------
# 3. CHECK MISSING VALUES
# --------------------------------------------------

print("\n1. MISSING VALUE ANALYSIS")

missing_values = df.isnull().sum()

missing_report = pd.DataFrame({
    "Column": missing_values.index,
    "Missing_Count": missing_values.values,
    "Missing_Percentage": (
        missing_values.values / len(df)
    ).round(4)
})

print(missing_report.to_string(index=False))


# --------------------------------------------------
# 4. CHECK DUPLICATE CUSTOMER IDs
# --------------------------------------------------

print("\n2. DUPLICATE CUSTOMER ID ANALYSIS")

duplicate_ids = df[
    df["customer_id"].duplicated(keep=False)
]

print(f"Duplicate ID records: {len(duplicate_ids)}")


# --------------------------------------------------
# 5. VALIDATE EMAIL ADDRESSES
# --------------------------------------------------

print("\n3. EMAIL VALIDATION")

email_pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

email_values = df["email"].astype("string").str.strip()

missing_emails = email_values.isna() | email_values.eq("")

df["email_valid"] = email_values.str.fullmatch(
    email_pattern,
    na=False
)

invalid_emails = df[
    (~df["email_valid"]) & (~missing_emails)
]

print(f"Valid email records: {int(df['email_valid'].sum())}")
print(f"Invalid email records: {len(invalid_emails)}")
print(f"Missing email records: {int(missing_emails.sum())}")



# --------------------------------------------------
# 6. VALIDATE PHONE NUMBERS
# --------------------------------------------------

print("\n4. PHONE NUMBER VALIDATION")

phone_pattern = r"^[6-9]\d{9}$"

# Convert phone values to text and remove extra spaces
phone_values = df["phone"].astype("string").str.strip()

# Identify missing phone numbers separately
missing_phones = phone_values.isna() | phone_values.eq("")

# Validate only non-missing phone numbers
df["phone_valid"] = phone_values.str.fullmatch(
    phone_pattern,
    na=False
)

invalid_phones = df[
    (~df["phone_valid"]) & (~missing_phones)
]

print(f"Valid phone records: {int(df['phone_valid'].sum())}")
print(f"Invalid phone records: {len(invalid_phones)}")
print(f"Missing phone records: {int(missing_phones.sum())}")



# --------------------------------------------------
# 7. CHECK INCONSISTENT CITY FORMATTING
# --------------------------------------------------

print("\n5. CITY FORMATTING ANALYSIS")

city_values = df["city"].dropna()

inconsistent_cities = city_values[
    city_values != city_values.str.strip().str.title()
]

print(f"Inconsistent city records: {len(inconsistent_cities)}")


# --------------------------------------------------
# 8. CHECK CUSTOMER STATUS FORMATTING
# --------------------------------------------------

print("\n6. CUSTOMER STATUS ANALYSIS")

status_values = df["customer_status"].dropna()

inconsistent_status = status_values[
    status_values != status_values.str.strip().str.title()
]

print(f"Inconsistent status records: {len(inconsistent_status)}")


# --------------------------------------------------
# 9. CREATE QUALITY SUMMARY
# --------------------------------------------------

total_records = len(df)


summary = pd.DataFrame({
    "Quality_Check": [
        "Missing Value Cells",
        "Duplicate Customer ID Records",
        "Invalid Email Records",
        "Missing Email Records",
        "Invalid Phone Records",
        "Inconsistent City Records",
        "Inconsistent Status Records"
    ],

    "Issue_Count": [
        int(missing_values.sum()),
        len(duplicate_ids),
        len(invalid_emails),
        int(missing_emails.sum()),
        len(invalid_phones),
        len(inconsistent_cities),
        len(inconsistent_status)
    ]
})



# --------------------------------------------------
# 10. SAVE PROFILING REPORT
# --------------------------------------------------

REPORT_FILE = REPORT_DIR / "data_profiling_report.xlsx"

with pd.ExcelWriter(REPORT_FILE, engine="openpyxl") as writer:

    missing_report.to_excel(
        writer,
        sheet_name="Missing Values",
        index=False
    )

    summary.to_excel(
        writer,
        sheet_name="Quality Summary",
        index=False
    )

    duplicate_ids.to_excel(
        writer,
        sheet_name="Duplicate IDs",
        index=False
    )

    invalid_emails.to_excel(
        writer,
        sheet_name="Invalid Emails",
        index=False
    )

    invalid_phones.to_excel(
        writer,
        sheet_name="Invalid Phones",
        index=False
    )
    # Format Missing Percentage column
    worksheet = writer.sheets["Missing Values"]

    for cell in worksheet["C"][1:]:
        cell.number_format = "0.00%"
     # Automatically adjust column widths
    for column in worksheet.columns:
        max_length = max(
            len(str(cell.value or "")) for cell in column
        )
        worksheet.column_dimensions[
            column[0].column_letter
        ].width = max_length + 3     

# --------------------------------------------------
# 11. DISPLAY FINAL SUMMARY
# --------------------------------------------------

print("\n======================================")
print("       PROFILING COMPLETED")
print("======================================")

print(summary.to_string(index=False))

print(f"\nReport saved successfully:\n{REPORT_FILE}")
