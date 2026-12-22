
import pandas as pd
from pathlib import Path

from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "customer_dataset.csv"

CLEANED_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "cleaned_customer_dataset.csv"
)

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "data_quality_comparison.xlsx"


# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

print("=" * 55)
print("       RAW VS CLEANED DATA QUALITY COMPARISON")
print("=" * 55)

raw_df = pd.read_csv(
    RAW_FILE,
    dtype={"customer_id": "string", "phone": "string"}
)

clean_df = pd.read_csv(
    CLEANED_FILE,
    dtype={"customer_id": "string", "phone": "string"}
)

print(f"\nRaw records: {len(raw_df)}")
print(f"Cleaned records: {len(clean_df)}")


# --------------------------------------------------
# 3. DEFINE VALIDATION RULES
# --------------------------------------------------

email_pattern = (
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

phone_pattern = r"^[6-9]\d{9}$"

required_columns = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "city",
    "state"
]

valid_status_values = ["Active", "Inactive", "Pending"]


# --------------------------------------------------
# 4. CREATE DATA QUALITY METRICS
# --------------------------------------------------


def calculate_quality_metrics(df):

    total_records = len(df)

    # 1. Completeness
    missing_cells = int(
        df[required_columns].isna().sum().sum()
    )

    total_required_cells = (
        total_records * len(required_columns)
    )

    completeness = (
        (total_required_cells - missing_cells)
        / total_required_cells
    ) * 100 if total_required_cells else 0

    # 2. Email validation
    missing_emails = int(df["email"].isna().sum())

    valid_emails = int(
        df["email"].str.fullmatch(
            email_pattern,
            na=False
        ).sum()
    )

    invalid_emails = (
        total_records - valid_emails - missing_emails
    )

    # 3. Phone validation
    missing_phones = int(df["phone"].isna().sum())

    valid_phones = int(
        df["phone"].str.fullmatch(
            phone_pattern,
            na=False
        ).sum()
    )

    invalid_phones = (
        total_records - valid_phones - missing_phones
    )

    total_validations = total_records * 2

    validity = (
        (valid_emails + valid_phones)
        / total_validations
    ) * 100 if total_validations else 0

    # 4. Uniqueness
    unique_ids = int(df["customer_id"].nunique())

    uniqueness = (
        unique_ids / total_records
    ) * 100 if total_records else 0

    # 5. Consistency
    city_values = df["city"].dropna().astype(str)

    consistent_cities = int(
        (
            city_values ==
            city_values.str.strip().str.title()
        ).sum()
    )

    valid_statuses = int(
        df["customer_status"].dropna().isin(
            valid_status_values
        ).sum()
    )

    city_count = int(df["city"].notna().sum())
    status_count = int(
        df["customer_status"].notna().sum()
    )

    total_consistency_checks = city_count + status_count

    consistency = (
        (consistent_cities + valid_statuses)
        / total_consistency_checks
    ) * 100 if total_consistency_checks else 0

    # 6. Overall quality
    overall = (
        completeness + validity + uniqueness + consistency
    ) / 4

    return {
        "Total Records": total_records,
        "Missing Required Cells": missing_cells,
        "Valid Emails": valid_emails,
        "Invalid Emails": invalid_emails,
        "Missing Emails": missing_emails,
        "Valid Phones": valid_phones,
        "Invalid Phones": invalid_phones,
        "Missing Phones": missing_phones,
        "Unique Customer IDs": unique_ids,
        "Duplicate ID Records": int(
            df["customer_id"].duplicated(keep=False).sum()
        ),
        "Completeness (%)": round(completeness, 2),
        "Validity (%)": round(validity, 2),
        "Uniqueness (%)": round(uniqueness, 2),
        "Consistency (%)": round(consistency, 2),
        "Overall Quality (%)": round(overall, 2)
    }


    


# --------------------------------------------------
# 5. CALCULATE BOTH DATASETS
# --------------------------------------------------

raw_metrics = calculate_quality_metrics(raw_df)

clean_metrics = calculate_quality_metrics(clean_df)


# --------------------------------------------------
# 6. CREATE COMPARISON REPORT
# --------------------------------------------------

comparison = pd.DataFrame({
    "Metric": list(raw_metrics.keys()),
    "Raw Dataset": list(raw_metrics.values()),
    "Cleaned Dataset": list(clean_metrics.values())
})

score_metrics = [
    "Completeness (%)",
    "Validity (%)",
    "Uniqueness (%)",
    "Consistency (%)",
    "Overall Quality (%)"
]

comparison["Improvement"] = None

for metric in score_metrics:
    comparison.loc[
        comparison["Metric"] == metric,
        "Improvement"
    ] = (
        clean_metrics[metric] - raw_metrics[metric]
    )

issue_metrics = [
    "Missing Required Cells",
    "Invalid Emails",
    "Missing Emails",
    "Invalid Phones",
    "Missing Phones",
    "Duplicate ID Records"
]

for metric in issue_metrics:
    comparison.loc[
        comparison["Metric"] == metric,
        "Improvement"
    ] = (
        raw_metrics[metric] - clean_metrics[metric]
    )

# --------------------------------------------------
# 7. RECORD CLEANING SUMMARY
# --------------------------------------------------

original_records = len(raw_df)
cleaned_records = len(clean_df)

records_removed = original_records - cleaned_records

duplicate_file = (
    BASE_DIR
    / "data"
    / "rejected"
    / "duplicate_customer_records.csv"
)

rejected_file = (
    BASE_DIR
    / "data"
    / "rejected"
    / "rejected_customer_records.csv"
)

duplicate_records = (
    len(pd.read_csv(duplicate_file))
    if duplicate_file.exists() else 0
)

rejected_records = (
    len(pd.read_csv(rejected_file))
    if rejected_file.exists() else 0
)

cleaning_summary = pd.DataFrame({
    "Metric": [
        "Original Records",
        "Cleaned Records",
        "Records Removed",
        "Duplicate Records File Count",
        "Rejected Records File Count"
    ],
    "Value": [
        original_records,
        cleaned_records,
        records_removed,
        duplicate_records,
        rejected_records
    ]
})


# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\nQUALITY COMPARISON")

print(comparison.to_string(index=False))

print("\nCLEANING SUMMARY")

print(cleaning_summary.to_string(index=False))



# --------------------------------------------------
# 9. EXPORT AND FORMAT EXCEL REPORT
# --------------------------------------------------

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    comparison.to_excel(
        writer,
        sheet_name="Quality Comparison",
        index=False
    )

    cleaning_summary.to_excel(
        writer,
        sheet_name="Cleaning Summary",
        index=False
    )

    # Define common formatting
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF",
        size=11
    )

    thin_border = Border(
        bottom=Side(style="thin", color="D9E2F3")
    )

    # Format both worksheets
    for sheet_name in ["Quality Comparison", "Cleaning Summary"]:

        ws = writer.sheets[sheet_name]

        # Format header row
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Add borders and alignment
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.border = thin_border
                cell.alignment = Alignment(
                    vertical="center"
                )

        # Automatically adjust column widths
        for column_cells in ws.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            column_letter = get_column_letter(
                column_cells[0].column
            )

            ws.column_dimensions[column_letter].width = (
                max_length + 5
            )

        # Freeze header row
        ws.freeze_panes = "A2"

        # Enable filters
        ws.auto_filter.ref = ws.dimensions

        # Set header height
        ws.row_dimensions[1].height = 25

    # Quality Comparison sheet formatting
    ws = writer.sheets["Quality Comparison"]

    # Format count columns as whole numbers
    for row in range(2, ws.max_row + 1):
        ws[f"B{row}"].number_format = "#,##0"
        ws[f"C{row}"].number_format = "#,##0"
        ws[f"D{row}"].number_format = "#,##0.00"

    # Keep quality scores as numeric values,
    # not Excel percentage-formatted values.
    for row in range(2, ws.max_row + 1):
        metric = ws[f"A{row}"].value

        if metric in score_metrics:
            ws[f"B{row}"].number_format = "0.00"
            ws[f"C{row}"].number_format = "0.00"
            ws[f"D{row}"].number_format = "0.00"

    # Cleaning Summary sheet formatting
    ws = writer.sheets["Cleaning Summary"]

    for row in range(2, ws.max_row + 1):
        ws[f"B{row}"].number_format = "#,##0"

    print("\nExcel formatting applied successfully.")



# --------------------------------------------------
# 10. COMPLETION MESSAGE
# --------------------------------------------------

print("\n" + "=" * 55)
print("       COMPARISON REPORT GENERATED")
print("=" * 55)

print(f"\nReport saved at:\n{OUTPUT_FILE}")
