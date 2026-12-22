
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="intelligent_data_management",
            port=3306
        )

        if connection.is_connected():
            print("MySQL database connected successfully!")
            return connection

    except Error as error:
        print(f"Database connection failed: {error}")

    return None


if __name__ == "__main__":
    connection = get_db_connection()

    if connection:
        connection.close()
        print("Database connection closed.")
