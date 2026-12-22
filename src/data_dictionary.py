
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

data_dictionary = [
    {
        "Column_Name": "customer_id",
        "Description": "Unique identifier assigned to each customer",
        "Data_Type": "String",
        "Validation_Rule": "Must be unique and not empty"
    },
    {
        "Column_Name": "first_name",
        "Description": "Customer's first name",
        "Data_Type": "String",
        "Validation_Rule": "Must not be empty"
    },
    {
        "Column_Name": "last_name",
        "Description": "Customer's last name",
        "Data_Type": "String",
        "Validation_Rule": "Must not be empty"
    },
    {
        "Column_Name": "email",
        "Description": "Customer's email address",
        "Data_Type": "String",
        "Validation_Rule": "Must follow a valid email format"
    },
    {
        "Column_Name": "phone",
        "Description": "Customer's contact number",
        "Data_Type": "String",
        "Validation_Rule": "Must contain 10 digits"
    },
    {
        "Column_Name": "gender",
        "Description": "Customer's gender",
        "Data_Type": "String",
        "Validation_Rule": "Must be Male or Female"
    },
    {
        "Column_Name": "city",
        "Description": "Customer's city",
        "Data_Type": "String",
        "Validation_Rule": "Must not be empty and should be standardised"
    },
    {
        "Column_Name": "state",
        "Description": "Customer's state",
        "Data_Type": "String",
        "Validation_Rule": "Must not be empty"
    },
    {
        "Column_Name": "country",
        "Description": "Customer's country",
        "Data_Type": "String",
        "Validation_Rule": "Must not be empty"
    },
    {
        "Column_Name": "registration_date",
        "Description": "Date when customer registered",
        "Data_Type": "Date",
        "Validation_Rule": "Must follow YYYY-MM-DD format"
    },
    {
        "Column_Name": "customer_status",
        "Description": "Current customer account status",
        "Data_Type": "String",
        "Validation_Rule": "Must be Active, Inactive, or Pending"
    }
]

df = pd.DataFrame(data_dictionary)

output_path = REPORT_DIR / "customer_data_dictionary.xlsx"
df.to_excel(output_path, index=False)

print("=" * 50)
print("       CUSTOMER DATA DICTIONARY")
print("=" * 50)

print(df.to_string(index=False))

print("\nData dictionary generated successfully!")
print(f"Excel report saved at: {output_path}")

