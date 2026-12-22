
import sys
import os
import re
import csv
from datetime import datetime

from collections import Counter
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from mysql.connector import Error


# --------------------------------------------------
# Project Configuration
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.append(PROJECT_ROOT)

from database.db_connection import get_db_connection

app = Flask(__name__)

app.secret_key = "intelligent_data_management_secret_key"

# Pagination configuration
RECORDS_PER_PAGE = 10


# --------------------------------------------------
# Audit Logging Helper
# --------------------------------------------------

def write_audit_log(cursor, customer_id, action_type, description):
    """Write an audit entry using the current database transaction."""
    cursor.execute(
        """
        INSERT INTO audit_logs (
            customer_id,
            action_type,
            action_description
        ) VALUES (%s, %s, %s)
        """,
        (customer_id, action_type, description)
    )


# --------------------------------------------------
# Data Quality Issues from Raw Dataset
# --------------------------------------------------

def get_data_quality_issues():

    raw_file = os.path.join(
        PROJECT_ROOT,
        "data",
        "raw",
        "customer_dataset.csv"
    )

    if not os.path.exists(raw_file):
        return []

    with open(
        raw_file,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        records = list(csv.DictReader(file))

    if not records:
        return []

    required_fields = [
        "first_name",
        "last_name",
        "phone",
        "city",
        "state"
    ]

    missing_values = sum(
        1
        for record in records
        for field in required_fields
        if not (record.get(field) or "").strip()
    )

    invalid_emails = sum(
        1
        for record in records
        if not re.match(
            r"^[\w.+-]+@[\w-]+\.[\w.-]+$",
            (record.get("email") or "").strip()
        )
    )

    invalid_phones = sum(
        1
        for record in records
        if not re.match(
            r"^[6-9]\d{9}$",
            (record.get("phone") or "").strip()
        )
    )

    customer_ids = [
        record.get("customer_id", "").strip()
        for record in records
        if record.get("customer_id", "").strip()
    ]

    id_counts = Counter(customer_ids)

    duplicate_ids = sum(
        count
        for count in id_counts.values()
        if count > 1
    )

    inconsistent_cities = sum(
        1
        for record in records
        if record.get("city")
        and record["city"].strip()
        != record["city"].strip().title()
    )

    valid_statuses = [
        "Active",
        "Inactive",
        "Pending"
    ]

    inconsistent_statuses = sum(
        1
        for record in records
        if record.get("customer_status")
        and record["customer_status"].strip()
        not in valid_statuses
    )

    return [
        {
            "name": "Missing Values",
            "count": missing_values,
            "description": "Missing customer information"
        },
        {
            "name": "Invalid Emails",
            "count": invalid_emails,
            "description": "Email addresses with invalid formats"
        },
        {
            "name": "Invalid Phone Numbers",
            "count": invalid_phones,
            "description": "Phone numbers with invalid formats"
        },
        {
            "name": "Duplicate Customer IDs",
            "count": duplicate_ids,
            "description": "Records having duplicated customer IDs"
        },
        {
            "name": "Inconsistent Cities",
            "count": inconsistent_cities,
            "description": "City names with inconsistent formatting"
        },
        {
            "name": "Inconsistent Statuses",
            "count": inconsistent_statuses,
            "description": "Customer statuses outside the allowed values"
        }
    ]


# --------------------------------------------------
# Dashboard Route
# --------------------------------------------------

@app.route("/")
def dashboard():

    metrics = {
        "total_records": 0,
        "completeness": 0,
        "validity": 0,
        "uniqueness": 0,
        "consistency": 0,
        "overall_quality": 0
    }

    customers = []

    search = request.args.get(
        "search",
        ""
    ).strip()

    try:
        page = max(
            1,
            int(request.args.get("page", 1))
        )
    except (ValueError, TypeError):
        page = 1

    total_customers = 0
    total_pages = 0

    connection = get_db_connection()

    if connection:

        cursor = connection.cursor(dictionary=True)

        try:

            # ------------------------------------------
            # 1. Calculate Data Quality Metrics
            # ------------------------------------------

            query = """
                SELECT
                    customer_id,
                    first_name,
                    last_name,
                    email,
                    phone,
                    city,
                    customer_status
                FROM customers
            """

            cursor.execute(query)

            records = cursor.fetchall()

            total_records = len(records)

            if total_records > 0:

                required_fields = [
                    "customer_id",
                    "first_name",
                    "last_name",
                    "email",
                    "phone",
                    "city",
                    "customer_status"
                ]

                total_required_cells = (
                    total_records * len(required_fields)
                )

                populated_cells = sum(
                    1
                    for record in records
                    for field in required_fields
                    if record[field] is not None
                    and str(record[field]).strip() != ""
                )

                completeness = (
                    populated_cells / total_required_cells
                ) * 100

                # Validity

                valid_email_count = sum(
                    1
                    for record in records
                    if record["email"]
                    and re.match(
                        r"^[\w.+-]+@[\w-]+\.[\w.-]+$",
                        record["email"].strip()
                    )
                )

                valid_phone_count = sum(
                    1
                    for record in records
                    if record["phone"]
                    and re.match(
                        r"^[6-9]\d{9}$",
                        str(record["phone"]).strip()
                    )
                )

                validity = (
                    (valid_email_count / total_records * 100)
                    +
                    (valid_phone_count / total_records * 100)
                ) / 2

                # Uniqueness

                unique_ids = len({
                    record["customer_id"]
                    for record in records
                    if record["customer_id"] is not None
                })

                uniqueness = (
                    unique_ids / total_records
                ) * 100

                # Consistency

                consistent_cities = sum(
                    1
                    for record in records
                    if record["city"]
                    and record["city"].strip()
                    == record["city"].strip().title()
                )

                valid_statuses = [
                    "Active",
                    "Inactive",
                    "Pending"
                ]

                consistent_statuses = sum(
                    1
                    for record in records
                    if record["customer_status"]
                    in valid_statuses
                )

                consistency = (
                    (consistent_cities / total_records * 100)
                    +
                    (consistent_statuses / total_records * 100)
                ) / 2

                # Overall Quality

                overall_quality = (
                    completeness
                    + validity
                    + uniqueness
                    + consistency
                ) / 4

                metrics = {
                    "total_records": total_records,
                    "completeness": round(completeness, 2),
                    "validity": round(validity, 2),
                    "uniqueness": round(uniqueness, 2),
                    "consistency": round(consistency, 2),
                    "overall_quality": round(overall_quality, 2)
                }

            # ------------------------------------------
            # 2. Customer Search
            # ------------------------------------------

            search_condition = """
                WHERE customer_id LIKE %s
                OR first_name LIKE %s
                OR last_name LIKE %s
                OR email LIKE %s
                OR phone LIKE %s
                OR city LIKE %s
                OR customer_status LIKE %s
            """

            if search:

                search_value = f"%{search}%"

                search_values = (
                    search_value,
                ) * 7

                count_query = (
                    "SELECT COUNT(*) AS total "
                    "FROM customers "
                    + search_condition
                )

                cursor.execute(
                    count_query,
                    search_values
                )

            else:

                cursor.execute(
                    "SELECT COUNT(*) AS total FROM customers"
                )

            total_customers = cursor.fetchone()["total"]

            # ------------------------------------------
            # 3. Calculate Pagination
            # ------------------------------------------

            total_pages = (
                total_customers + RECORDS_PER_PAGE - 1
            ) // RECORDS_PER_PAGE

            if total_pages > 0:
                page = min(page, total_pages)
            else:
                page = 1

            offset = (
                page - 1
            ) * RECORDS_PER_PAGE

            # ------------------------------------------
            # 4. Fetch Customer Records for Current Page
            # ------------------------------------------

            customer_query = """
                SELECT
                    customer_id,
                    first_name,
                    last_name,
                    email,
                    phone,
                    city,
                    customer_status
                FROM customers
            """

            if search:
                customer_query += search_condition

            customer_query += """
                ORDER BY customer_id
                LIMIT %s OFFSET %s
            """

            if search:

                cursor.execute(
                    customer_query,
                    search_values + (
                        RECORDS_PER_PAGE,
                        offset
                    )
                )

            else:

                cursor.execute(
                    customer_query,
                    (
                        RECORDS_PER_PAGE,
                        offset
                    )
                )

            customers = cursor.fetchall()

        finally:

            cursor.close()
            connection.close()

    # ------------------------------------------
    # 5. Get Raw Dataset Issues
    # ------------------------------------------

    issue_summary = get_data_quality_issues()

    # ------------------------------------------
    # 6. Retrieve Historical Data Quality Scores
    # ------------------------------------------

    quality_history = []
    history_connection = get_db_connection()

    if history_connection:
        history_cursor = history_connection.cursor(dictionary=True)

        try:
            history_cursor.execute("""
                SELECT
                    snapshot_date,
                    total_records,
                    completeness,
                    validity,
                    uniqueness_score,
                    consistency,
                    overall_quality
                FROM data_quality_history
                ORDER BY snapshot_date ASC
            """)

            quality_history = history_cursor.fetchall()

            # Convert dates to strings so they can be used safely in Chart.js.
            for snapshot in quality_history:
                if snapshot.get("snapshot_date"):
                    snapshot["snapshot_date"] = snapshot["snapshot_date"].strftime("%Y-%m-%d")

        except Error as error:
            print(f"Unable to retrieve data quality history: {error}")

        finally:
            history_cursor.close()
            history_connection.close()

    # ------------------------------------------
    # 7. Render Dashboard
    # ------------------------------------------

    return render_template(
        "index.html",
        issue_summary=issue_summary,
        customers=customers,
        search=search,
        page=page,
        total_pages=total_pages,
        total_customers=total_customers,
        quality_history=quality_history,
        **metrics
    )


# --------------------------------------------------
# Add Customer Route
# --------------------------------------------------

@app.route("/customer/add", methods=["GET", "POST"])
def add_customer():

    if request.method == "GET":
        return render_template("add_customer.html")

    # Read and clean submitted form values.
    customer_id = request.form.get("customer_id", "").strip().upper()
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    gender = request.form.get("gender", "").strip()
    city = request.form.get("city", "").strip().title()
    state = request.form.get("state", "").strip().title()
    country = request.form.get("country", "").strip().title()
    customer_status = request.form.get("customer_status", "").strip()

    # Validate required fields.
    if not all([customer_id, first_name, last_name, email, customer_status]):
        flash("Customer ID, first name, last name, email and status are required.", "error")
        return render_template("add_customer.html")

    if not re.match(r"^[A-Za-z0-9_-]{3,30}$", customer_id):
        flash("Customer ID must contain 3-30 letters, numbers, hyphens or underscores.", "error")
        return render_template("add_customer.html")

    if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", email):
        flash("Please enter a valid email address.", "error")
        return render_template("add_customer.html")

    if phone and not re.match(r"^[6-9]\d{9}$", phone):
        flash("Please enter a valid 10-digit Indian mobile number.", "error")
        return render_template("add_customer.html")

    if gender and gender not in ["Male", "Female", "Other"]:
        flash("Please select a valid gender.", "error")
        return render_template("add_customer.html")

    if customer_status not in ["Active", "Inactive", "Pending"]:
        flash("Please select a valid customer status.", "error")
        return render_template("add_customer.html")

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed. Customer was not added.", "error")
        return render_template("add_customer.html")

    cursor = connection.cursor()

    try:
        # Prevent duplicate customer IDs.
        cursor.execute(
            "SELECT customer_id FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        if cursor.fetchone():
            flash("This Customer ID already exists. Please enter a different ID.", "error")
            return render_template("add_customer.html")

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
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, CURDATE(), %s)
        """

        insert_values = (
            customer_id,
            first_name,
            last_name,
            email,
            phone or None,
            gender or None,
            city or None,
            state or None,
            country or None,
            customer_status
        )

        cursor.execute(insert_query, insert_values)

        write_audit_log(
            cursor,
            customer_id,
            "CREATE",
            f"Created customer {first_name} {last_name}."
        )

        connection.commit()

        flash("Customer added successfully!", "success")
        return redirect(url_for("customer_details", customer_id=customer_id))

    except Error as error:
        connection.rollback()
        print(f"Customer creation failed: {error}")
        flash("Unable to add customer. Please check the information and try again.", "error")
        return render_template("add_customer.html")

    finally:
        cursor.close()
        connection.close()


# --------------------------------------------------
# Customer Details Route
# --------------------------------------------------

@app.route("/customer/<customer_id>")
def customer_details(customer_id):

    connection = get_db_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT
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
            FROM customers
            WHERE customer_id = %s
        """

        cursor.execute(query, (customer_id,))
        customer = cursor.fetchone()

    finally:

        cursor.close()
        connection.close()

    if not customer:
        return "Customer not found", 404

    return render_template(
        "customer_details.html",
        customer=customer
    )


# --------------------------------------------------
# Edit Customer Route
# --------------------------------------------------

@app.route(
    "/customer/<customer_id>/edit",
    methods=["GET", "POST"]
)
def edit_customer(customer_id):

    connection = get_db_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor(dictionary=True)

    try:

        # ------------------------------------------
        # 1. Retrieve Existing Customer
        # ------------------------------------------

        cursor.execute(
            """
            SELECT *
            FROM customers
            WHERE customer_id = %s
            """,
            (customer_id,)
        )

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found", 404

        # ------------------------------------------
        # 2. Process Submitted Form
        # ------------------------------------------

        if request.method == "POST":

            first_name = request.form.get(
                "first_name", ""
            ).strip()

            last_name = request.form.get(
                "last_name", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip()

            phone = request.form.get(
                "phone", ""
            ).strip()

            city = request.form.get(
                "city", ""
            ).strip()

            state = request.form.get(
                "state", ""
            ).strip()

            customer_status = request.form.get(
                "customer_status", ""
            ).strip()

            # --------------------------------------
            # 3. Validate Customer Information
            # --------------------------------------

            if not first_name or not last_name or not email:

                flash(
                    "First name, last name and email are required."
                )

                return render_template(
                    "edit_customer.html",
                    customer=customer
                )

            if not re.match(
                r"^[\w.+-]+@[\w-]+\.[\w.-]+$",
                email
            ):

                flash("Please enter a valid email address.")

                return render_template(
                    "edit_customer.html",
                    customer=customer
                )

            if phone and not re.match(
                r"^[6-9]\d{9}$",
                phone
            ):

                flash("Please enter a valid 10-digit phone number.")

                return render_template(
                    "edit_customer.html",
                    customer=customer
                )

            if customer_status not in [
                "Active",
                "Inactive",
                "Pending"
            ]:

                flash("Invalid customer status.")

                return render_template(
                    "edit_customer.html",
                    customer=customer
                )

            # --------------------------------------
            # 4. Update Customer in MySQL
            # --------------------------------------

            update_query = """
                UPDATE customers
                SET
                    first_name = %s,
                    last_name = %s,
                    email = %s,
                    phone = %s,
                    city = %s,
                    state = %s,
                    customer_status = %s
                WHERE customer_id = %s
            """

            update_values = (
                first_name,
                last_name,
                email,
                phone,
                city,
                state,
                customer_status,
                customer_id
            )

            cursor.execute(
                update_query,
                update_values
            )

            write_audit_log(
                cursor,
                customer_id,
                "UPDATE",
                (
                    f"Updated customer. Previous name: "
                    f"{customer.get('first_name', '')} {customer.get('last_name', '')}; "
                    f"new name: {first_name} {last_name}; "
                    f"previous email: {customer.get('email', '')}; "
                    f"new email: {email}; "
                    f"previous status: {customer.get('customer_status', '')}; "
                    f"new status: {customer_status}."
                )
            )

            connection.commit()

            flash(
                "Customer information updated successfully!"
            )

            return redirect(
                url_for(
                    "customer_details",
                    customer_id=customer_id
                )
            )

        # ------------------------------------------
        # 5. Display Edit Form
        # ------------------------------------------

        return render_template(
            "edit_customer.html",
            customer=customer
        )

    except Error as error:

        connection.rollback()

        return f"Database update failed: {error}", 500

    finally:

        cursor.close()
        connection.close()


# --------------------------------------------------
# Application Entry Point
# --------------------------------------------------
# --------------------------------------------------
# Delete Customer Route
# --------------------------------------------------

@app.route("/customer/<customer_id>/delete", methods=["POST"])
def delete_customer(customer_id):

    connection = get_db_connection()

    if not connection:
        flash("Database connection failed.", "error")
        return redirect(url_for("dashboard"))

    cursor = connection.cursor()

    try:

        # Check whether customer exists
        cursor.execute(
            "SELECT customer_id FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        customer = cursor.fetchone()

        if not customer:
            flash("Customer not found.", "error")
            return redirect(url_for("dashboard"))

        # Record the deletion in the same transaction.
        write_audit_log(
            cursor,
            customer_id,
            "DELETE",
            f"Deleted customer with ID {customer_id}."
        )

        # Delete customer using parameterized query
        cursor.execute(
            "DELETE FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        connection.commit()

        flash("Customer deleted successfully.", "success")

        return redirect(url_for("dashboard"))

    except Error as error:

        connection.rollback()

        print(f"Customer deletion failed: {error}")

        flash("Unable to delete customer. Please try again.", "error")

        return redirect(
            url_for("customer_details", customer_id=customer_id)
        )

    finally:

        cursor.close()
        connection.close()
# --------------------------------------------------
# Audit Logs Route with Search and Filters
# --------------------------------------------------

@app.route("/audit-logs")
def audit_logs():

    # Read filter values submitted through the audit log form.
    customer_id = request.args.get("customer_id", "").strip()
    action_type = request.args.get("action_type", "").strip().upper()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    # Accept only the action types supported by the audit table.
    if action_type not in ["CREATE", "UPDATE", "DELETE"]:
        action_type = ""

    # Validate dates before sending them to MySQL.
    try:
        if start_date:
            datetime.strptime(start_date, "%Y-%m-%d")
        if end_date:
            datetime.strptime(end_date, "%Y-%m-%d")
        if start_date and end_date and start_date > end_date:
            flash("Start date cannot be later than end date.", "error")
            start_date = ""
            end_date = ""
    except ValueError:
        flash("Please enter valid dates for the audit log filters.", "error")
        start_date = ""
        end_date = ""

    connection = get_db_connection()

    if not connection:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                log_id,
                customer_id,
                action_type,
                action_description,
                performed_at
            FROM audit_logs
            WHERE 1 = 1
        """
        parameters = []

        if customer_id:
            query += " AND customer_id LIKE %s"
            parameters.append(f"%{customer_id}%")

        if action_type:
            query += " AND action_type = %s"
            parameters.append(action_type)

        if start_date:
            query += " AND performed_at >= %s"
            parameters.append(f"{start_date} 00:00:00")

        if end_date:
            query += " AND performed_at < DATE_ADD(%s, INTERVAL 1 DAY)"
            parameters.append(end_date)

        query += " ORDER BY performed_at DESC, log_id DESC"

        cursor.execute(query, tuple(parameters))
        logs = cursor.fetchall()

    except Error as error:
        print(f"Unable to retrieve audit logs: {error}")
        return "Unable to retrieve audit logs.", 500

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "audit_logs.html",
        logs=logs,
        customer_id=customer_id,
        action_type=action_type,
        start_date=start_date,
        end_date=end_date
    )


# --------------------------------------------------
# Application Entry Point
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
