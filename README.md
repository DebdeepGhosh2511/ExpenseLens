# ExpenseLens
### Enterprise Expense Analytics & Financial Controls Platform

ExpenseLens is an end-to-end expense analytics and financial controls solution designed to help organizations monitor employee expenditure, analyze spending patterns, and identify potential financial control exceptions.

The project combines Python-based synthetic data generation, ETL processing, MySQL database management, SQL analytics, and Power BI dashboards to simulate an enterprise expense monitoring environment.

---

## Project Overview

Organizations process numerous employee expense claims and corporate card transactions. Without proper monitoring, identifying unusual spending patterns, duplicate claims, and weaknesses in approval controls can become difficult.

ExpenseLens addresses this problem by providing a centralized analytics solution that:

- Monitors organizational expenditure.
- Analyzes spending across departments, categories, and vendors.
- Tracks approved, pending, and rejected expense claims.
- Identifies potential duplicate expense claims.
- Detects employee self-approval exceptions.
- Reconciles corporate card transactions against expense claims.
- Highlights potential financial control exceptions for further investigation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Synthetic data generation and ETL |
| Pandas | Data manipulation and validation |
| Faker | Synthetic enterprise data generation |
| MySQL | Relational database management |
| SQL | Business analytics and financial control queries |
| Power BI | Interactive analytics and risk monitoring dashboards |
| Git & GitHub | Version control |

## System Architecture

```text
       Synthetic Data Generation
                  |
                  v
          Python Data Pipeline
                  |
          Data Validation
                  |
                  v
             MySQL DB
                  |
                  v
       SQL Analytics & Control Views
                  |
                  v
              Power BI
                  |
          +-------+-------+
          |               |
          v               v
    Executive        Financial Controls
    Overview         & Risk Monitoring
```

## Database Design

The project uses three primary relational tables.

### 1. Employees

Stores employee master information.

| Column | Description |
|---|---|
| Employee_ID | Unique employee identifier |
| Employee_Name | Employee name |
| Department | Employee department |
| Grade | Employee grade |
| Manager_ID | Reporting manager identifier |

### 2. Expense Claims

Stores employee expense reimbursement records.

| Column | Description |
|---|---|
| Claim_ID | Unique claim identifier |
| Employee_ID | Employee submitting the claim |
| Expense_Date | Date of expense |
| Category | Expense category |
| Vendor | Merchant or vendor |
| Amount | Claimed amount |
| Payment_Method | Payment method |
| Approver_ID | Employee responsible for approval |
| Status | Approved, Pending, or Rejected |

### 3. Corporate Card Transactions

Stores corporate card transaction information.

| Column | Description |
|---|---|
| Transaction_ID | Unique transaction identifier |
| Employee_ID | Employee associated with transaction |
| Transaction_Date | Transaction date |
| Merchant | Transaction merchant |
| Amount | Transaction amount |
| Status | Transaction status |

### Database Relationships

- `employees.Employee_ID` → `expense_claims.Employee_ID`
- `employees.Employee_ID` → `corporate_card_transactions.Employee_ID`

The employee master table acts as the common reference table for expense claims and corporate card transactions.

## Python ETL Pipeline

The Python pipeline handles data generation, validation, and database loading.

### Data Generation

Synthetic enterprise data is generated using Python and Faker.

The generated datasets include:

- 150 employee records.
- 3,020 expense claims.
- 1,800 corporate card transaction records.

### Data Loading and Validation

The ETL pipeline uses Pandas and MySQL Connector to:

1. Read generated CSV datasets.
2. Validate required columns and data values.
3. Check employee references.
4. Identify invalid records.
5. Load validated records into MySQL.
6. Maintain a rejection report for records that fail validation.

## SQL Analytics and Financial Controls

SQL is used to generate business insights and identify potential financial control exceptions.

### Business Analytics

- Department-wise approved expenditure.
- Category-wise spending analysis.
- Monthly expense trends.
- Vendor-wise expenditure.
- Executive KPI summaries.

### Financial Control Checks

| Control | Description |
|---|---|
| Self-Approval Detection | Identifies claims where the employee and approver are the same |
| Duplicate Claim Detection | Identifies claims with matching employee, vendor, date, and amount |
| Corporate Card Reconciliation | Identifies card transactions without matching expense claims |
| Amount Mismatch Detection | Identifies differences between matched card transactions and claims |
| Potential Double Reimbursement | Identifies possible overlap between settled corporate card transactions and approved personal-payment claims |

These checks identify potential exceptions requiring investigation. They do not independently establish fraud or financial loss.

## Power BI Dashboards

ExpenseLens includes two interactive Power BI report pages.

### 1. Executive Overview

Provides a consolidated view of organizational expense performance.

**Key Performance Indicators:**
- Total Approved Spending
- Approved Claims
- Pending Claims
- Rejected Claims
- Average Approved Claim Value
- Total Expense Claims

**Visualizations:**
- Department-wise Spending
- Category-wise Spending
- Monthly Spending Trends
- Vendor-wise Spending

### 2. Financial Controls & Risk Monitoring

Focuses on potential financial control weaknesses and transaction reconciliation.

**Key monitoring components:**
- Self-Approval Exceptions
- Self-Approval Exception Count
- Potential Duplicate Claims
- Unmatched Corporate Card Transactions
- Potential Corporate Card Amount Mismatches
- Potential Double Reimbursement Monitoring

The current synthetic dataset produced:
- 20 self-approval exceptions.
- Zero matches under the defined potential double reimbursement criteria.

Other exception counts are derived from the SQL views and depend on the matching criteria.

## Project Structure

```text
ExpenseLens/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── scripts/
│   ├── 01_generate_data.py
│   └── 03_load_mysql.py
│
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_business_analysis.sql
│   ├── 03_financial_controls.sql
│   └── 05_dashboard_views.sql
│
├── powerbi/
│   ├── ExpenseLens.pbix
│   └── screenshots/
│       ├── executive_overview.png
│       └── financial_controls.png
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Execution

### Prerequisites

- Python 3.x
- MySQL Server
- MySQL Workbench
- Power BI Desktop

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ExpenseLens
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local `.env` file using `.env.example`.

Configure your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=expenselens
```

Never commit your actual `.env` file.

### 5. Generate Synthetic Data

```bash
python scripts/01_generate_data.py
```

### 6. Create Database Tables

Execute the following SQL file using MySQL Workbench:

```text
sql/01_create_tables.sql
```

### 7. Load Data into MySQL

```bash
python scripts/03_load_mysql.py
```

### 8. Execute SQL Analytics

Execute the following SQL files in MySQL Workbench:

```text
sql/02_business_analysis.sql
sql/03_financial_controls.sql
sql/05_dashboard_views.sql
```

These scripts generate analytical results and views used by the Power BI dashboards.

### 9. Open Power BI Dashboard

Open:

```text
powerbi/ExpenseLens.pbix
```

Configure the MySQL connection for your local environment if required.

## Data Disclaimer

ExpenseLens uses entirely synthetic employee, expense claim, and corporate card transaction data generated for demonstration and educational purposes.

The project is not connected to any real organization's financial system, bank account, or ERP platform.

Potential control exceptions are indicators for further investigation and should not be interpreted as confirmed fraud, misconduct, or financial loss.

## Future Enhancements

- Automated financial control alerts.
- Advanced anomaly detection using machine learning.
- Role-based access and approval monitoring.
- Integration with enterprise ERP systems.
- Automated financial reporting.
- More advanced transaction reconciliation techniques.

## Author

**Debdeep Ghosh**

B.Tech — Computer Science and Engineering  
Heritage Institute of Technology, Kolkata
