
USE expenselens;

CREATE TABLE employees (
    Employee_ID VARCHAR(10) PRIMARY KEY,
    Employee_Name VARCHAR(100) NOT NULL,
    Department VARCHAR(50) NOT NULL,
    Grade VARCHAR(10) NOT NULL,
    Manager_ID VARCHAR(10),

    CONSTRAINT fk_employee_manager
        FOREIGN KEY (Manager_ID)
        REFERENCES employees(Employee_ID)
);

CREATE TABLE expense_claims (
    Claim_ID VARCHAR(15) PRIMARY KEY,
    Employee_ID VARCHAR(10) NOT NULL,
    Expense_Date DATE NOT NULL,
    Category VARCHAR(50) NOT NULL,
    Vendor VARCHAR(100) NOT NULL,
    Amount DECIMAL(12,2) NOT NULL,
    Payment_Method VARCHAR(30) NOT NULL,
    Approver_ID VARCHAR(10) NOT NULL,
    Status VARCHAR(20) NOT NULL,

    CONSTRAINT chk_claim_amount
        CHECK (Amount > 0),

    CONSTRAINT fk_claim_employee
        FOREIGN KEY (Employee_ID)
        REFERENCES employees(Employee_ID),

    CONSTRAINT fk_claim_approver
        FOREIGN KEY (Approver_ID)
        REFERENCES employees(Employee_ID)
);

CREATE TABLE corporate_card_transactions (
    Transaction_ID VARCHAR(15) PRIMARY KEY,
    Employee_ID VARCHAR(10) NOT NULL,
    Transaction_Date DATE NOT NULL,
    Merchant VARCHAR(100) NOT NULL,
    Amount DECIMAL(12,2) NOT NULL,
    Status VARCHAR(20) NOT NULL,

    CONSTRAINT chk_card_amount
        CHECK (Amount > 0),

    CONSTRAINT fk_card_employee
        FOREIGN KEY (Employee_ID)
        REFERENCES employees(Employee_ID)
);

CREATE INDEX idx_claim_employee
ON expense_claims(Employee_ID);

CREATE INDEX idx_claim_date
ON expense_claims(Expense_Date);

CREATE INDEX idx_card_employee
ON corporate_card_transactions(Employee_ID);
