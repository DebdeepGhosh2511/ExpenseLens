
USE expenselens;

-- 1. Executive KPI summary
CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    COUNT(*) AS Total_Claims,
    SUM(Status = 'Approved') AS Approved_Claims,
    SUM(Status = 'Pending') AS Pending_Claims,
    SUM(Status = 'Rejected') AS Rejected_Claims,
    ROUND(SUM(CASE
        WHEN Status = 'Approved' THEN Amount ELSE 0
    END), 2) AS Total_Approved_Spending,
    ROUND(AVG(CASE
        WHEN Status = 'Approved' THEN Amount
    END), 2) AS Average_Approved_Claim
FROM expense_claims;


-- 2. Department dashboard
CREATE OR REPLACE VIEW vw_department_spending AS
SELECT
    e.Department,
    COUNT(c.Claim_ID) AS Approved_Claims,
    ROUND(SUM(c.Amount), 2) AS Total_Spending,
    ROUND(AVG(c.Amount), 2) AS Average_Claim
FROM expense_claims c
JOIN employees e
    ON c.Employee_ID = e.Employee_ID
WHERE c.Status = 'Approved'
GROUP BY e.Department;


-- 3. Monthly dashboard
CREATE OR REPLACE VIEW vw_monthly_spending AS
SELECT
    DATE_FORMAT(Expense_Date, '%Y-%m') AS Month,
    COUNT(*) AS Approved_Claims,
    ROUND(SUM(Amount), 2) AS Total_Spending,
    ROUND(AVG(Amount), 2) AS Average_Claim
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY DATE_FORMAT(Expense_Date, '%Y-%m');


-- 4. Category dashboard
CREATE OR REPLACE VIEW vw_category_spending AS
SELECT
    Category,
    COUNT(*) AS Approved_Claims,
    ROUND(SUM(Amount), 2) AS Total_Spending,
    ROUND(AVG(Amount), 2) AS Average_Claim
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY Category;


-- 5. Vendor dashboard
CREATE OR REPLACE VIEW vw_vendor_spending AS
SELECT
    Vendor,
    COUNT(*) AS Approved_Claims,
    ROUND(SUM(Amount), 2) AS Total_Spending
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY Vendor;


-- 6. Financial control exceptions
CREATE OR REPLACE VIEW vw_self_approval_exceptions AS
SELECT
    Claim_ID,
    Employee_ID,
    Approver_ID,
    Expense_Date,
    Amount,
    Status
FROM expense_claims
WHERE Employee_ID = Approver_ID;


-- Verify views
SELECT * FROM vw_executive_kpis;
SELECT * FROM vw_department_spending;
SELECT * FROM vw_monthly_spending;
SELECT * FROM vw_category_spending;
SELECT * FROM vw_vendor_spending;
SELECT * FROM vw_self_approval_exceptions;


CREATE OR REPLACE VIEW vw_duplicate_claims AS
SELECT
    Employee_ID,
    Vendor,
    Expense_Date,
    Amount,
    COUNT(*) AS Duplicate_Count,
    GROUP_CONCAT(Claim_ID ORDER BY Claim_ID) AS Claim_IDs
FROM expense_claims
GROUP BY
    Employee_ID,
    Vendor,
    Expense_Date,
    Amount
HAVING COUNT(*) > 1;


USE expenselens;

-- 8. Unmatched corporate card transactions
CREATE OR REPLACE VIEW vw_unmatched_card_transactions AS
SELECT
    t.Transaction_ID,
    t.Employee_ID,
    t.Transaction_Date,
    t.Merchant,
    t.Amount,
    t.Status
FROM corporate_card_transactions t
WHERE NOT EXISTS (
    SELECT 1
    FROM expense_claims c
    WHERE c.Employee_ID = t.Employee_ID
      AND c.Expense_Date = t.Transaction_Date
      AND c.Amount = t.Amount
      AND c.Payment_Method = 'Corporate Card'
);

-- 9. Potential corporate card amount mismatches
CREATE OR REPLACE VIEW vw_card_amount_mismatches AS
SELECT
    t.Transaction_ID,
    c.Claim_ID,
    t.Employee_ID,
    t.Transaction_Date,
    t.Merchant,
    c.Vendor,
    t.Amount AS Card_Amount,
    c.Amount AS Claim_Amount,
    ROUND(ABS(t.Amount - c.Amount), 2) AS Amount_Difference
FROM corporate_card_transactions t
JOIN expense_claims c
    ON c.Employee_ID = t.Employee_ID
   AND c.Expense_Date = t.Transaction_Date
   AND LOWER(TRIM(c.Vendor)) = LOWER(TRIM(t.Merchant))
   AND c.Payment_Method = 'Corporate Card'
WHERE ABS(t.Amount - c.Amount) > 0.01;

-- 10. Potential double reimbursements
CREATE OR REPLACE VIEW vw_potential_double_reimbursements AS
SELECT
    t.Transaction_ID,
    c.Claim_ID,
    t.Employee_ID,
    t.Transaction_Date,
    t.Merchant,
    t.Amount
FROM corporate_card_transactions t
JOIN expense_claims c
    ON c.Employee_ID = t.Employee_ID
   AND c.Expense_Date = t.Transaction_Date
   AND c.Amount = t.Amount
   AND LOWER(TRIM(c.Vendor)) = LOWER(TRIM(t.Merchant))
WHERE t.Status = 'Settled'
  AND c.Status = 'Approved'
  AND c.Payment_Method = 'Personal Payment';

-- Verify the three views
SELECT * FROM vw_unmatched_card_transactions;
SELECT * FROM vw_card_amount_mismatches;
SELECT * FROM vw_potential_double_reimbursements;

