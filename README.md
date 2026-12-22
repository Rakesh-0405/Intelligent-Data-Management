# Intelligent Data Management & Data Quality Monitoring System

## 1. Project Overview

The Intelligent Data Management & Data Quality Monitoring System is a Python-based application designed to manage customer information, identify data quality issues, clean inaccurate records, and monitor data quality through an interactive dashboard.

The project demonstrates practical data management concepts, data profiling, data validation, data cleansing, database integration, CRUD operations, audit logging, and data quality monitoring.

## 2. Project Objectives

- Identify missing, invalid, duplicate, and inconsistent customer records.
- Perform automated data cleaning and validation.
- Generate data profiling reports and quality scorecards.
- Store and manage customer information using MySQL.
- Provide an interactive dashboard for monitoring data quality.
- Maintain audit logs for customer record changes.
- Track data quality performance through historical snapshots.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and application logic |
| Pandas | Data analysis and cleaning |
| NumPy | Data processing |
| MySQL | Database management |
| Flask | Web application framework |
| HTML & CSS | Dashboard interface |
| JavaScript | Dashboard interactions |
| Chart.js | Data visualization |
| OpenPyXL | Excel report generation |
| VS Code | Development environment |

## 4. Key Features

### Data Generation
- Generates a sample customer dataset.
- Introduces sample data quality issues for testing.

### Data Profiling
- Identifies missing values.
- Detects duplicate customer IDs.
- Validates email addresses and phone numbers.
- Identifies inconsistent city names and customer statuses.

### Data Cleaning
- Removes duplicate records.
- Validates customer information.
- Separates rejected records.
- Generates a cleaned customer dataset.

### Data Quality Monitoring
Measures four important dimensions:
- Completeness
- Validity
- Uniqueness
- Consistency

### Customer Management
- Add customer records.
- View customer details.
- Update customer information.
- Delete customer records.
- Search customer information.

### Audit Logging
- Records CREATE, UPDATE, and DELETE operations.
- Supports filtering by customer ID, action type, and date.

### Historical Data Quality Monitoring
- Saves daily data quality snapshots.
- Stores quality scores in MySQL.
- Displays historical quality trends on the dashboard.

## 5. Project Structure

```text
Intelligent_Data_Management/
│
├── dashboard/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   └── app.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── rejected/
│
├── database/
│   └── db_connection.py
│
├── docs/
├── reports/
├── src/
│   ├── generate_dataset.py
│   ├── data_cleaning.py
│   ├── data_dictionary.py
│   ├── data_profiling.py
│   ├── data_quality_score.py
│   ├── data_quality_comparison.py
│   ├── data_quality_history.py
│   └── load_data_to_mysql.py
│
├── tests/
├── .gitignore
└── README.md
```

## 6. Database

Database name: `intelligent_data_management`

Main tables:
- `customers` – Stores customer information.
- `audit_logs` – Stores customer activity history.
- `data_quality_history` – Stores daily quality snapshots.

## 7. Installation and Execution

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd Intelligent_Data_Management
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install pandas numpy openpyxl mysql-connector-python flask matplotlib
```

### Step 5: Configure MySQL

1. Start MySQL using XAMPP.
2. Create the database `intelligent_data_management`.
3. Configure the connection settings in `database/db_connection.py`.
4. Create the required database tables.

### Step 6: Run the application

```bash
python dashboard/app.py
```

Open the following URL in your browser:

```text
http://127.0.0.1:5000
```

## 8. Data Processing Commands

Run these commands from the project root directory.

Generate sample data:

```bash
python src/generate_dataset.py
```

Clean the dataset:

```bash
python src/data_cleaning.py
```

Generate data profiling report:

```bash
python src/data_profiling.py
```

Generate data quality scorecard:

```bash
python src/data_quality_score.py
```

Compare raw and cleaned data:

```bash
python src/data_quality_comparison.py
```

Load data into MySQL:

```bash
python src/load_data_to_mysql.py
```

Save a daily quality snapshot:

```bash
python src/data_quality_history.py
```

## 9. Reports Generated

The reports folder contains:

- Customer Data Dictionary
- Data Profiling Report
- Data Quality Scorecard
- Data Quality Comparison Report

## 10. Project Outcome

The application demonstrates an end-to-end data management workflow, from identifying data quality issues in raw customer data to cleaning, validation, database storage, monitoring, and reporting.

It provides a practical example of how data quality controls and monitoring can improve the reliability and usability of business data.

## 11. Future Enhancements

- Schedule automated daily quality snapshots.
- Add role-based authentication and access control.
- Introduce automated data quality alerts.
- Support larger datasets and additional data sources.
- Add advanced data quality reporting and analytics.
