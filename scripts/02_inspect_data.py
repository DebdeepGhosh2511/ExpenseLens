
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

# Load all datasets
employees = pd.read_csv(RAW_DIR / "employee_master.csv")
claims = pd.read_csv(RAW_DIR / "expense_claims.csv")
cards = pd.read_csv(RAW_DIR / "corporate_card_transactions.csv")

datasets = {
    "Employee Master": employees,
    "Expense Claims": claims,
    "Corporate Card Transactions": cards
}

for name, df in datasets.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    print("\nShape:", df.shape)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nSample records:")
    print(df.head(3).to_string(index=False))


# Check employee references
valid_employee_ids = set(employees["Employee_ID"])

invalid_claim_employees = claims[
    ~claims["Employee_ID"].isin(valid_employee_ids)
]

invalid_card_employees = cards[
    ~cards["Employee_ID"].isin(valid_employee_ids)
]

print("\nEmployee reference validation:")
print("Invalid claim employee IDs:", len(invalid_claim_employees))
print("Invalid card employee IDs:", len(invalid_card_employees))

# Basic expense analysis
print("\nExpense totals by category:")
print(
    claims.groupby("Category")["Amount"]
    .agg(["count", "sum", "mean"])
    .round(2)
)

print("\nExpense totals by status:")
print(
    claims.groupby("Status")["Amount"]
    .agg(["count", "sum"])
    .round(2)
)
