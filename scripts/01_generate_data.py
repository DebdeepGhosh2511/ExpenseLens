
import random
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker
from datetime import date

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)
Faker.seed(42)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

NUM_EMPLOYEES = 150
NUM_CLAIMS = 3000
NUM_CARD_TRANSACTIONS = 1800

DEPARTMENTS = [
    "Technology",
    "Consulting",
    "Finance",
    "HR",
    "Operations"
]

GRADES = ["G1", "G2", "G3"]

CATEGORIES = [
    "Hotel",
    "Flight",
    "Meals",
    "Cab",
    "Office Supplies"
]

VENDORS = {
    "Hotel": ["Taj Hotels", "ITC Hotels", "Marriott", "Lemon Tree"],
    "Flight": ["IndiGo", "Air India", "Vistara", "Akasa Air"],
    "Meals": ["Restaurant A", "Restaurant B", "Food Court", "Cafe Central"],
    "Cab": ["Uber", "Ola", "BluSmart"],
    "Office Supplies": ["Amazon Business", "Office Depot", "Staples"]
}

POLICY_LIMITS = {
    "Hotel": 8000,
    "Flight": 12000,
    "Meals": 2000,
    "Cab": 1500,
    "Office Supplies": 5000
}

CITIES = [
    "Kolkata",
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad"
]



EXPENSE_DATE_START = date(2026, 1, 1)
EXPENSE_DATE_END = date(2026, 12, 11)


# --------------------------------------------------
# 2. GENERATE EMPLOYEE MASTER
# --------------------------------------------------

employees = []

employee_ids = [
    f"E{i:03d}" for i in range(1, NUM_EMPLOYEES + 1)
]

# First 15 employees act as managers.
manager_pool = employee_ids[:15]

for i, employee_id in enumerate(employee_ids):

    if employee_id in manager_pool:
        possible_managers = [
            manager for manager in manager_pool
            if manager != employee_id
        ]
    else:
        possible_managers = manager_pool

    employees.append({
        "Employee_ID": employee_id,
        "Employee_Name": fake.name(),
        "Department": random.choice(DEPARTMENTS),
        "Grade": random.choice(GRADES),
        "Manager_ID": random.choice(possible_managers)
    })

employee_df = pd.DataFrame(employees)


# --------------------------------------------------
# 3. GENERATE EXPENSE CLAIMS
# --------------------------------------------------

claims = []

for i in range(1, NUM_CLAIMS + 1):

    employee_id = random.choice(employee_ids)

    employee = employee_df[
        employee_df["Employee_ID"] == employee_id
    ].iloc[0]

    category = random.choice(CATEGORIES)
    vendor = random.choice(VENDORS[category])

    base_limit = POLICY_LIMITS[category]

    # Generate mostly normal expense amounts.
    if random.random() < 0.12:
        amount = round(
            random.uniform(base_limit * 1.05, base_limit * 2),
            2
        )
    else:
        amount = round(
            random.uniform(base_limit * 0.10, base_limit),
            2
        )

    payment_method = random.choices(
        ["Corporate Card", "Personal Payment"],
        weights=[0.60, 0.40]
    )[0]

    approver_id = employee["Manager_ID"]

    # Introduce a controlled self-approval exception.
    if i % 150 == 0:
        approver_id = employee_id

    claims.append({
        "Claim_ID": f"C{i:05d}",
        "Employee_ID": employee_id,
        "Date": fake.date_between(
            start_date=EXPENSE_DATE_START,
            end_date=EXPENSE_DATE_END
        ),
        "Category": category,
        "Vendor": vendor,
        "Amount": amount,
        "Payment_Method": payment_method,
        "Approver_ID": approver_id,
        "Status": random.choice(
            ["Approved", "Pending", "Rejected"]
        )
    })

claims_df = pd.DataFrame(claims)

claims_df["Date"] = pd.to_datetime(claims_df["Date"])


# --------------------------------------------------
# 4. INTRODUCE DUPLICATE-LOOKING CLAIMS
# --------------------------------------------------

# Create 20 controlled duplicate submissions.
duplicate_source = claims_df.sample(
    n=20,
    random_state=42
).copy()

duplicate_source["Claim_ID"] = [
    f"C{i:05d}" for i in range(NUM_CLAIMS + 1, NUM_CLAIMS + 21)
]

claims_df = pd.concat(
    [claims_df, duplicate_source],
    ignore_index=True
)


# --------------------------------------------------
# 5. GENERATE CORPORATE CARD TRANSACTIONS
# --------------------------------------------------

card_eligible_claims = claims_df[
    claims_df["Payment_Method"] == "Corporate Card"
].copy()

# Use 1400 claims as the basis for card transactions.
matched_claims = card_eligible_claims.sample(
    n=1400,
    random_state=43
).reset_index(drop=True)

card_transactions = []

for i, claim in matched_claims.iterrows():

    amount = float(claim["Amount"])

    # 20% of these records have an amount discrepancy.
    if i % 5 == 0:
        amount = round(
            amount + random.choice([-500, 500, 750]),
            2
        )

    card_transactions.append({
        "Transaction_ID": f"T{i + 1:05d}",
        "Employee_ID": claim["Employee_ID"],
        "Date": claim["Date"],
        "Merchant": claim["Vendor"],
        "Amount": amount,
        "Status": "Settled"
    })


# Add 400 card transactions with no corresponding claim.
for i in range(1401, NUM_CARD_TRANSACTIONS + 1):

    employee_id = random.choice(employee_ids)
    category = random.choice(CATEGORIES)
    vendor = random.choice(VENDORS[category])

    amount = round(
        random.uniform(200, POLICY_LIMITS[category] * 1.5),
        2
    )

    card_transactions.append({
        "Transaction_ID": f"T{i:05d}",
        "Employee_ID": employee_id,
        "Date": fake.date_between(
            start_date=EXPENSE_DATE_START,
            end_date=EXPENSE_DATE_END
        ),
        "Merchant": vendor,
        "Amount": amount,
        "Status": random.choice(["Settled", "Pending"])
    })

card_df = pd.DataFrame(card_transactions)

card_df["Date"] = pd.to_datetime(card_df["Date"])


# --------------------------------------------------
# 6. SAVE DATASETS
# --------------------------------------------------

employee_df.to_csv(
    RAW_DIR / "employee_master.csv",
    index=False
)

claims_df.to_csv(
    RAW_DIR / "expense_claims.csv",
    index=False
)

card_df.to_csv(
    RAW_DIR / "corporate_card_transactions.csv",
    index=False
)


# --------------------------------------------------
# 7. DISPLAY SUMMARY
# --------------------------------------------------

print("\n======================================")
print("       EXPENSELENS DATA GENERATION")
print("======================================")

print(f"Employees generated: {len(employee_df)}")
print(f"Expense claims generated: {len(claims_df)}")
print(f"Corporate card transactions: {len(card_df)}")

print("\nFiles saved in:", RAW_DIR)

print("\nExpense claim sample:")
print(claims_df.head())

print("\nCorporate card sample:")
print(card_df.head())

print("\nData generation completed successfully!")
