
import os
import sys
import re
from datetime import date
from mysql.connector import Error

# Project root path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.append(PROJECT_ROOT)

from database.db_connection import get_db_connection


def save_daily_quality_snapshot():

    connection = get_db_connection()

    if not connection:
        print("Database connection failed.")
        return

    cursor = connection.cursor(dictionary=True)

    try:
        # Get customer records
        cursor.execute("""
            SELECT
                customer_id,
                first_name,
                last_name,
                email,
                phone,
                city,
                customer_status
            FROM customers
        """)

        records = cursor.fetchall()
        total_records = len(records)

        if total_records == 0:
            print("No customer records found.")
            return

        # Completeness
        required_fields = [
            "customer_id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "city",
            "customer_status"
        ]

        total_cells = total_records * len(required_fields)

        populated_cells = sum(
            1
            for record in records
            for field in required_fields
            if record[field] is not None
            and str(record[field]).strip() != ""
        )

        completeness = populated_cells / total_cells * 100

        # Validity
        valid_emails = sum(
            1 for record in records
            if record["email"]
            and re.match(
                r"^[\w.+-]+@[\w-]+\.[\w.-]+$",
                record["email"].strip()
            )
        )

        valid_phones = sum(
            1 for record in records
            if record["phone"]
            and re.match(
                r"^[6-9]\d{9}$",
                str(record["phone"]).strip()
            )
        )

        validity = (
            valid_emails / total_records * 100
            + valid_phones / total_records * 100
        ) / 2

        # Uniqueness
        unique_ids = len({
            record["customer_id"]
            for record in records
            if record["customer_id"] is not None
        })

        uniqueness_score = unique_ids / total_records * 100

        # Consistency
        consistent_cities = sum(
            1 for record in records
            if record["city"]
            and record["city"].strip()
            == record["city"].strip().title()
        )

        valid_statuses = ["Active", "Inactive", "Pending"]

        consistent_statuses = sum(
            1 for record in records
            if record["customer_status"] in valid_statuses
        )

        consistency = (
            consistent_cities / total_records * 100
            + consistent_statuses / total_records * 100
        ) / 2

        # Overall quality
        overall_quality = (
            completeness
            + validity
            + uniqueness_score
            + consistency
        ) / 4

        # Save daily snapshot
        snapshot_date = date.today()

        query = """
            INSERT INTO data_quality_history (
                snapshot_date,
                total_records,
                completeness,
                validity,
                uniqueness_score,
                consistency,
                overall_quality
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                total_records = VALUES(total_records),
                completeness = VALUES(completeness),
                validity = VALUES(validity),
                uniqueness_score = VALUES(uniqueness_score),
                consistency = VALUES(consistency),
                overall_quality = VALUES(overall_quality)
        """

        values = (
            snapshot_date,
            total_records,
            round(completeness, 2),
            round(validity, 2),
            round(uniqueness_score, 2),
            round(consistency, 2),
            round(overall_quality, 2)
        )

        cursor.execute(query, values)
        connection.commit()

        print("Daily data quality snapshot saved successfully!")
        print(f"Snapshot Date: {snapshot_date}")
        print(f"Total Records: {total_records}")
        print(f"Completeness: {completeness:.2f}%")
        print(f"Validity: {validity:.2f}%")
        print(f"Uniqueness: {uniqueness_score:.2f}%")
        print(f"Consistency: {consistency:.2f}%")
        print(f"Overall Quality: {overall_quality:.2f}%")

    except Error as error:
        connection.rollback()
        print(f"Unable to save snapshot: {error}")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    save_daily_quality_snapshot()
