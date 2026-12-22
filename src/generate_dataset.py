
import pandas as pd
import numpy as np
import random

from pathlib import Path
from datetime import datetime, timedelta


# --------------------------------------------------
# 1. PROJECT DIRECTORY
# --------------------------------------------------

random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. SAMPLE CUSTOMER DATA
# --------------------------------------------------

first_names = [
    "Rahul", "Priya", "Amit", "Sneha", "Arjun",
    "Anjali", "Vikram", "Kavya", "Rohit", "Pooja",
    "Kiran", "Neha", "Suresh", "Divya", "Manoj"
]

last_names = [
    "Sharma", "Reddy", "Patel", "Kumar", "Verma",
    "Rao", "Singh", "Gupta", "Mehta", "Naidu"
]

cities = [
    "Hyderabad", "Bengaluru", "Chennai", "Mumbai",
    "Delhi", "Pune", "Kolkata", "Vijayawada"
]

states = [
    "Telangana", "Karnataka", "Tamil Nadu", "Maharashtra",
    "Delhi", "Maharashtra", "West Bengal", "Andhra Pradesh"
]

genders = ["Male", "Female"]

statuses = ["Active", "Inactive", "Pending"]


# --------------------------------------------------
# 3. GENERATE 10,000 CUSTOMER RECORDS
# --------------------------------------------------

records = []

for i in range(1, 10001):

    first_name = random.choice(first_names)
    last_name = random.choice(last_names)

    city_index = random.randint(0, len(cities) - 1)

    email = (
        first_name.lower()
        + "."
        + last_name.lower()
        + str(i)
        + "@gmail.com"
    )

    phone = "9" + "".join(
        random.choices("0123456789", k=9)
    )

    registration_date = (
        datetime(2023, 1, 1)
        + timedelta(days=random.randint(0, 1000))
    )

    record = {
        "customer_id": f"CUST{i:05d}",
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "gender": random.choice(genders),
        "city": cities[city_index],
        "state": states[city_index],
        "country": "India",
        "registration_date": registration_date.strftime("%Y-%m-%d"),
        "customer_status": random.choice(statuses)
    }

    records.append(record)


# Convert records into a Pandas DataFrame

df = pd.DataFrame(records)


# --------------------------------------------------
# 4. INTRODUCE DATA QUALITY ISSUES
# --------------------------------------------------

# Missing values

for column in ["first_name", "last_name", "phone", "city", "state"]:

    indexes = np.random.choice(
        df.index,
        size=100,
        replace=False
    )

    df.loc[indexes, column] = None


# Invalid email addresses

invalid_email_indexes = np.random.choice(
    df.index,
    size=100,
    replace=False
)

for index in invalid_email_indexes:
    df.loc[index, "email"] = "invalid-email"


# Invalid phone numbers

invalid_phone_indexes = np.random.choice(
    df.index,
    size=100,
    replace=False
)

for index in invalid_phone_indexes:
    df.loc[index, "phone"] = "12345"


# Duplicate customer IDs

duplicate_indexes = np.random.choice(
    df.index,
    size=100,
    replace=False
)

for index in duplicate_indexes:
    df.loc[index, "customer_id"] = "CUST00001"


# Inconsistent city formatting

df.loc[10:30, "city"] = " hyderabad "
df.loc[31:45, "city"] = "BANGALORE"


# Inconsistent customer status formatting

df.loc[50:60, "customer_status"] = "active"
df.loc[61:70, "customer_status"] = "INACTIVE"


# --------------------------------------------------
# 5. SAVE DATASET FILES
# --------------------------------------------------

csv_path = RAW_DIR / "customer_dataset.csv"

excel_path = RAW_DIR / "customer_dataset.xlsx"

df.to_csv(csv_path, index=False)

df.to_excel(excel_path, index=False)


# --------------------------------------------------
# 6. DISPLAY GENERATION SUMMARY
# --------------------------------------------------

print("\n====================================")
print(" CUSTOMER DATASET GENERATED")
print("====================================")

print(f"Total records: {len(df)}")

print(f"\nCSV file saved at:\n{csv_path}")

print(f"\nExcel file saved at:\n{excel_path}")

print("\nDataset preview:")

print(df.head())

print("\nDataset information:")

df.info()

print("\n====================================")
print(" DATASET GENERATION COMPLETED")
print("====================================")
