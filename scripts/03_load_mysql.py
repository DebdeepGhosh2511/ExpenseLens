
import os
import sys
from pathlib import Path

import pandas as pd
import mysql.connector
from dotenv import load_dotenv


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "expenselens")
}


# ==================================================
# 2. EXTRACT: LOAD CSV FILES
# ==================================================

def extract_data():

    print("\n========== EXPENSELENS ETL PIPELINE ==========")
    print("\n[EXTRACT] Reading source CSV files...")

    files = {
        "employees": RAW_DIR / "employee_master.csv",
        "claims": RAW_DIR / "expense_claims.csv",
        "cards": RAW_DIR / "corporate_card_transactions.csv"
    }

    for name, path in files.items():
        if not path.exists():
            raise FileNotFoundError(f"Source file not found: {path}")

    employees = pd.read_csv(files["employees"])
    claims = pd.read_csv(files["claims"])
    cards = pd.read_csv(files["cards"])

    print(f"Employees extracted: {len(employees)}")
    print(f"Claims extracted: {len(claims)}")
    print(f"Card transactions extracted: {len(cards)}")

    return employees, claims, cards


# ==================================================
# 3. TRANSFORM: VALIDATE AND CLEAN DATA
# ==================================================

def validate_columns(df, required_columns, dataset_name):

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing columns: {missing_columns}"
        )


def transform_data(employees, claims, cards):

    print("\n[TRANSFORM] Validating and cleaning data...")

    # Required column validation
    validate_columns(
        employees,
        ["Employee_ID", "Employee_Name", "Department",
         "Grade", "Manager_ID"],
        "Employee Master"
    )

    validate_columns(
        claims,
        ["Claim_ID", "Employee_ID", "Date", "Category",
         "Vendor", "Amount", "Payment_Method",
         "Approver_ID", "Status"],
        "Expense Claims"
    )

    validate_columns(
        cards,
        ["Transaction_ID", "Employee_ID", "Date",
         "Merchant", "Amount", "Status"],
        "Card Transactions"
    )

    # Preserve original data for rejection reporting.
    original_data = {
        "employees": employees.copy(),
        "claims": claims.copy(),
        "cards": cards.copy()
    }

    # Remove surrounding whitespace from text fields.
    for df in [employees, claims, cards]:
        for column in df.select_dtypes(include="object").columns:
            df[column] = df[column].str.strip()

    # Convert dates and amounts.
    claims["Date"] = pd.to_datetime(
        claims["Date"], errors="coerce"
    )

    cards["Date"] = pd.to_datetime(
        cards["Date"], errors="coerce"
    )

    claims["Amount"] = pd.to_numeric(
        claims["Amount"], errors="coerce"
    )

    cards["Amount"] = pd.to_numeric(
        cards["Amount"], errors="coerce"
    )

    # Validate unique source IDs.
    employees = employees[
        employees["Employee_ID"].notna()
        & ~employees["Employee_ID"].duplicated(keep=False)
    ].copy()

    claims = claims[
        claims["Claim_ID"].notna()
        & ~claims["Claim_ID"].duplicated(keep=False)
    ].copy()

    cards = cards[
        cards["Transaction_ID"].notna()
        & ~cards["Transaction_ID"].duplicated(keep=False)
    ].copy()

    # Required fields.
    employees = employees.dropna(
        subset=[
            "Employee_ID", "Employee_Name",
            "Department", "Grade", "Manager_ID"
        ]
    )

    claims = claims.dropna(
        subset=[
            "Claim_ID", "Employee_ID", "Date",
            "Category", "Vendor", "Amount",
            "Payment_Method", "Approver_ID", "Status"
        ]
    )

    cards = cards.dropna(
        subset=[
            "Transaction_ID", "Employee_ID",
            "Date", "Merchant", "Amount", "Status"
        ]
    )

    # Positive financial amounts.
    claims = claims[claims["Amount"] > 0].copy()
    cards = cards[cards["Amount"] > 0].copy()

    # Validate employee manager references.
    valid_employee_ids = set(employees["Employee_ID"])

    employees = employees[
        employees["Manager_ID"].isin(valid_employee_ids)
        & (employees["Employee_ID"] != employees["Manager_ID"])
    ].copy()

    # Recheck employee references after filtering.
    valid_employee_ids = set(employees["Employee_ID"])

    claims = claims[
        claims["Employee_ID"].isin(valid_employee_ids)
        & claims["Approver_ID"].isin(valid_employee_ids)
    ].copy()

    cards = cards[
        cards["Employee_ID"].isin(valid_employee_ids)
    ].copy()

    # Save basic rejection report.
    rejected = []

    datasets = [
        ("employees", original_data["employees"],
         employees, "Employee_ID"),
        ("claims", original_data["claims"],
         claims, "Claim_ID"),
        ("cards", original_data["cards"],
         cards, "Transaction_ID")
    ]

    for name, original, valid, id_column in datasets:

        valid_ids = set(valid[id_column].dropna().astype(str))

        for _, row in original.iterrows():

            source_id = str(row[id_column])

            if source_id not in valid_ids:
                rejected.append({
                    "Dataset": name,
                    "Source_ID": source_id,
                    "Reason": "Failed validation; manual inspection required"
                })

    rejection_df = pd.DataFrame(
        rejected,
        columns=["Dataset", "Source_ID", "Reason"]
    )

    rejection_df.to_csv(
        PROCESSED_DIR / "etl_rejections.csv",
        index=False
    )

    print("\nValidation summary:")
    print("Valid employees:", len(employees))
    print("Valid claims:", len(claims))
    print("Valid card transactions:", len(cards))
    print("Rejected records:", len(rejection_df))

    return employees, claims, cards


# ==================================================
# 4. LOAD: CONNECT TO MYSQL
# ==================================================

def load_data(employees, claims, cards):

    print("\n[LOAD] Connecting to MySQL...")

    if not DB_CONFIG["password"]:
        raise ValueError(
            "DB_PASSWORD is missing. Check your .env file."
        )

    connection = mysql.connector.connect(**DB_CONFIG)
    cursor = connection.cursor()

    try:

        # ------------------------------------------
        # A. LOAD EMPLOYEES
        # ------------------------------------------

        print("\nLoading employees...")

        # First insert employees without manager references.
        employee_query = """
            INSERT INTO employees
            (Employee_ID, Employee_Name, Department, Grade, Manager_ID)
            VALUES (%s, %s, %s, %s, NULL)
            ON DUPLICATE KEY UPDATE
                Employee_Name = VALUES(Employee_Name),
                Department = VALUES(Department),
                Grade = VALUES(Grade)
        """

        employee_data = [
            (
                row.Employee_ID,
                row.Employee_Name,
                row.Department,
                row.Grade
            )
            for row in employees.itertuples(index=False)
        ]

        cursor.executemany(employee_query, employee_data)

        # Update manager relationships after all employees exist.
        manager_query = """
            UPDATE employees
            SET Manager_ID = %s
            WHERE Employee_ID = %s
        """

        manager_data = [
            (row.Manager_ID, row.Employee_ID)
            for row in employees.itertuples(index=False)
        ]

        cursor.executemany(manager_query, manager_data)

        # ------------------------------------------
        # B. LOAD EXPENSE CLAIMS
        # ------------------------------------------

        print("Loading expense claims...")

        claim_query = """
            INSERT INTO expense_claims
            (
                Claim_ID, Employee_ID, Expense_Date,
                Category, Vendor, Amount,
                Payment_Method, Approver_ID, Status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                Amount = VALUES(Amount),
                Status = VALUES(Status)
        """

        claim_data = [
            (
                row.Claim_ID,
                row.Employee_ID,
                row.Date.date(),
                row.Category,
                row.Vendor,
                float(row.Amount),
                row.Payment_Method,
                row.Approver_ID,
                row.Status
            )
            for row in claims.itertuples(index=False)
        ]

        cursor.executemany(claim_query, claim_data)

        # ------------------------------------------
        # C. LOAD CORPORATE CARD TRANSACTIONS
        # ------------------------------------------

        print("Loading corporate card transactions...")

        card_query = """
            INSERT INTO corporate_card_transactions
            (
                Transaction_ID, Employee_ID,
                Transaction_Date, Merchant,
                Amount, Status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                Amount = VALUES(Amount),
                Status = VALUES(Status)
        """

        card_data = [
            (
                row.Transaction_ID,
                row.Employee_ID,
                row.Date.date(),
                row.Merchant,
                float(row.Amount),
                row.Status
            )
            for row in cards.itertuples(index=False)
        ]

        cursor.executemany(card_query, card_data)

        connection.commit()

        print("\nAll records successfully loaded!")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# ==================================================
# 5. VERIFY DATABASE RECORD COUNTS
# ==================================================

def verify_database():

    print("\n[VERIFY] Checking MySQL record counts...")

    connection = mysql.connector.connect(**DB_CONFIG)
    cursor = connection.cursor()

    try:

        tables = [
            "employees",
            "expense_claims",
            "corporate_card_transactions"
        ]

        for table in tables:

            cursor.execute(f"SELECT COUNT(*) FROM {table}")

            count = cursor.fetchone()[0]

            print(f"{table}: {count} records")

    finally:
        cursor.close()
        connection.close()


# ==================================================
# 6. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        employees, claims, cards = extract_data()

        employees, claims, cards = transform_data(
            employees, claims, cards
        )

        load_data(employees, claims, cards)

        verify_database()

        print("\n========== ETL COMPLETED SUCCESSFULLY ==========")

    except Exception as error:

        print("\nETL PIPELINE FAILED!")
        print("Error:", error)

        sys.exit(1)
