
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "customer_dataset.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = BASE_DIR / "data" / "rejected"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD CUSTOMER DATA
# --------------------------------------------------

print("=" * 50)
print("       CUSTOMER DATA CLEANING")
print("=" * 50)

df = pd.read_csv(
    RAW_FILE,
    dtype={
        "customer_id": "string",
        "phone": "string"
    }
)

print(f"\nOriginal records: {len(df)}")


# --------------------------------------------------
# 3. REMOVE DUPLICATE CUSTOMER IDs
# --------------------------------------------------

print("\n1. DUPLICATE CUSTOMER ID CLEANING")

duplicate_mask = df.duplicated(
    subset=["customer_id"],
    keep="first"
)

duplicate_records = df[duplicate_mask].copy()

df = df[~duplicate_mask].copy()

print(f"Duplicate records removed: {len(duplicate_records)}")


# --------------------------------------------------
# 4. STANDARDISE TEXT FORMATTING
# --------------------------------------------------

print("\n2. TEXT STANDARDISATION")

text_columns = [
    "first_name",
    "last_name",
    "email",
    "phone",
    "gender",
    "city",
    "state",
    "country",
    "customer_status"
]

for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

# Standardise names
df["first_name"] = df["first_name"].str.title()
df["last_name"] = df["last_name"].str.title()

# Standardise email addresses
df["email"] = df["email"].str.lower()

# Standardise city and state names
df["city"] = df["city"].str.title()
df["state"] = df["state"].str.title()

# Standardise customer status
df["customer_status"] = df["customer_status"].str.title()

# Standardise gender
df["gender"] = df["gender"].str.title()

print("Text formatting standardised successfully.")


# --------------------------------------------------
# 5. VALIDATE EMAIL ADDRESSES
# --------------------------------------------------

print("\n3. EMAIL VALIDATION")

email_pattern = (
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

df["email_valid"] = df["email"].str.fullmatch(
    email_pattern,
    na=False
)

invalid_email_records = df[~df["email_valid"]].copy()

print(f"Invalid email records: {len(invalid_email_records)}")


# --------------------------------------------------
# 6. VALIDATE PHONE NUMBERS
# --------------------------------------------------

print("\n4. PHONE VALIDATION")

phone_pattern = r"^[6-9]\d{9}$"

df["phone_valid"] = df["phone"].str.fullmatch(
    phone_pattern,
    na=False
)

invalid_phone_records = df[
    df["phone"].notna() & (~df["phone_valid"])
].copy()

print(f"Invalid phone records: {len(invalid_phone_records)}")


# --------------------------------------------------
# 7. IDENTIFY MISSING REQUIRED VALUES
# --------------------------------------------------

print("\n5. MISSING VALUE HANDLING")

required_columns = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "city",
    "state"
]

missing_required_mask = df[required_columns].isna().any(axis=1)

missing_records = df[missing_required_mask].copy()

print(f"Records with missing required values: {len(missing_records)}")


# --------------------------------------------------
# 8. CREATE REJECTED RECORDS
# --------------------------------------------------

print("\n6. REJECT INVALID RECORDS")

rejected_mask = (
    (~df["email_valid"])
    | (~df["phone_valid"])
    | missing_required_mask
)

rejected_records = df[rejected_mask].copy()

clean_df = df[~rejected_mask].copy()

print(f"Rejected records: {len(rejected_records)}")


# --------------------------------------------------
# 9. REMOVE VALIDATION HELPER COLUMNS
# --------------------------------------------------

clean_df = clean_df.drop(
    columns=["email_valid", "phone_valid"]
)

rejected_records = rejected_records.drop(
    columns=["email_valid", "phone_valid"]
)


# --------------------------------------------------
# 10. SAVE CLEANED AND REJECTED DATA
# --------------------------------------------------

clean_file = PROCESSED_DIR / "cleaned_customer_dataset.csv"

rejected_file = REJECTED_DIR / "rejected_customer_records.csv"

duplicate_file = REJECTED_DIR / "duplicate_customer_records.csv"

clean_df.to_csv(clean_file, index=False)

rejected_records.to_csv(rejected_file, index=False)

duplicate_records.to_csv(duplicate_file, index=False)


# --------------------------------------------------
# 11. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 50)
print("       DATA CLEANING COMPLETED")
print("=" * 50)

print(f"Original records: {len(pd.read_csv(RAW_FILE))}")
print(f"Duplicate records removed: {len(duplicate_records)}")
print(f"Rejected records: {len(rejected_records)}")
print(f"Clean records: {len(clean_df)}")

print("\nFiles saved successfully:")
print(f"Cleaned data: {clean_file}")
print(f"Rejected data: {rejected_file}")
print(f"Duplicate data: {duplicate_file}")

print("\n" + "=" * 50)
