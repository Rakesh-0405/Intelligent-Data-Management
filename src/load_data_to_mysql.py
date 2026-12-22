
import pandas as pd
import mysql.connector
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "cleaned_customer_dataset.csv"
)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "intelligent_data_management",
    "port": 3306
}


def load_customers():

    connection = None
    cursor = None

    try:
        # Step 1: Read cleaned CSV file
        df = pd.read_csv(CSV_FILE)

        print(f"CSV loaded successfully: {len(df)} records")

        # Step 2: Handle missing values
        df = df.astype(object).where(pd.notna(df), None)

        # Step 3: Connect to MySQL
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()

        print("Connected to MySQL successfully!")

        # Step 4: Prepare INSERT query
        insert_query = """
            INSERT INTO customers (
                customer_id,
                first_name,
                last_name,
                email,
                phone,
                gender,
                city,
                state,
                country,
                registration_date,
                customer_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # Step 5: Prepare records
        columns = [
            "customer_id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "gender",
            "city",
            "state",
            "country",
            "registration_date",
            "customer_status"
        ]

        records = [
            tuple(row)
            for row in df[columns].itertuples(index=False, name=None)
        ]

        # Step 6: Insert in small batches
        batch_size = 25
        total_inserted = 0

        for start in range(0, len(records), batch_size):

            batch = records[start:start + batch_size]

            cursor.executemany(insert_query, batch)

            total_inserted += cursor.rowcount

            connection.commit()

            print(f"Inserted {total_inserted} records so far...")

        print("\nCustomer data loaded successfully!")
        print(f"Total records inserted: {total_inserted}")

    except Exception as error:

        if connection and connection.is_connected():
            connection.rollback()

        print(f"Data loading failed: {error}")

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

        print("Database connection closed.")


if __name__ == "__main__":
    load_customers()
