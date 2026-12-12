
USE expenselens;

-- =========================================================
-- EXPENSELENS
-- FINANCIAL CONTROLS AND CORPORATE CARD RECONCILIATION
-- =========================================================


-- QUERY 1: DATA QUALITY CHECKS
-- Check completeness and uniqueness of card transactions.

-- 1A. Total card transactions
SELECT
    COUNT(*) AS Total_Card_Transactions
FROM corporate_card_transactions;


-- 1B. Incomplete transactions
SELECT
    COUNT(*) AS Incomplete_Transactions
FROM corporate_card_transactions
WHERE Transaction_ID IS NULL
   OR Employee_ID IS NULL
   OR Transaction_Date IS NULL
   OR Amount IS NULL
   OR Merchant IS NULL
   OR Status IS NULL;


-- 1C. Duplicate transaction IDs
SELECT
    Transaction_ID,
    COUNT(*) AS Record_Count
FROM corporate_card_transactions
GROUP BY Transaction_ID
HAVING COUNT(*) > 1;


-- 1D. Invalid financial amounts
SELECT
    Transaction_ID,
    Employee_ID,
    Amount
FROM corporate_card_transactions
WHERE Amount <= 0;


-- =========================================================
-- QUERY 2: SEGREGATION OF DUTIES (SoD)
-- Identify potential employee self-approval exceptions.
-- =========================================================

SELECT
    Claim_ID,
    Employee_ID,
    Approver_ID,
    Category,
    Vendor,
    Amount,
    Status
FROM expense_claims
WHERE Employee_ID = Approver_ID;


-- =========================================================
-- QUERY 3: POTENTIAL DUPLICATE EXPENSE CLAIMS
-- Same employee, vendor, date and amount.
-- =========================================================

SELECT
    Employee_ID,
    Vendor,
    Expense_Date,
    Amount,
    COUNT(*) AS Duplicate_Count,
    GROUP_CONCAT(Claim_ID) AS Claim_IDs,
    SUM(CASE
        WHEN Status = 'Approved' THEN 1
        ELSE 0
    END) AS Approved_Claim_Count
FROM expense_claims
GROUP BY
    Employee_ID,
    Vendor,
    Expense_Date,
    Amount
HAVING COUNT(*) > 1
ORDER BY Duplicate_Count DESC;


-- =========================================================
-- QUERY 4: CORPORATE CARD RECONCILIATION SUMMARY
-- Exact matching on employee, date and amount.
-- Only corporate-card claims are considered.
-- =========================================================

SELECT
    COUNT(*) AS Total_Card_Transactions,

    SUM(CASE
        WHEN EXISTS (
            SELECT 1
            FROM expense_claims ec
            WHERE ec.Employee_ID = ct.Employee_ID
              AND ec.Expense_Date = ct.Transaction_Date
              AND ec.Amount = ct.Amount
              AND ec.Payment_Method = 'Corporate Card'
        )
        THEN 1 ELSE 0
    END) AS Matched_Transactions,

    SUM(CASE
        WHEN NOT EXISTS (
            SELECT 1
            FROM expense_claims ec
            WHERE ec.Employee_ID = ct.Employee_ID
              AND ec.Expense_Date = ct.Transaction_Date
              AND ec.Amount = ct.Amount
              AND ec.Payment_Method = 'Corporate Card'
        )
        THEN 1 ELSE 0
    END) AS Unmatched_Transactions

FROM corporate_card_transactions ct;


-- =========================================================
-- QUERY 5: POTENTIAL AMOUNT MISMATCHES
-- Same employee, date and merchant, different amount.
-- =========================================================

SELECT
    ct.Transaction_ID,
    ec.Claim_ID,
    ct.Employee_ID,
    ct.Merchant,
    ec.Vendor,
    ct.Transaction_Date,
    ct.Amount AS Card_Amount,
    ec.Amount AS Claim_Amount,

    ROUND(
        ABS(ct.Amount - ec.Amount), 2
    ) AS Amount_Difference

FROM corporate_card_transactions ct

JOIN expense_claims ec
    ON ct.Employee_ID = ec.Employee_ID
    AND ct.Transaction_Date = ec.Expense_Date
    AND LOWER(TRIM(ct.Merchant)) = LOWER(TRIM(ec.Vendor))
    AND ec.Payment_Method = 'Corporate Card'

WHERE ABS(ct.Amount - ec.Amount) > 0.01

ORDER BY Amount_Difference DESC;


-- =========================================================
-- QUERY 6: POTENTIAL DOUBLE REIMBURSEMENT
-- Settled corporate card transaction matches an approved
-- personal-payment claim for the same employee, date,
-- merchant and amount.
-- =========================================================

SELECT
    ct.Transaction_ID,
    ec.Claim_ID,
    ct.Employee_ID,
    ct.Merchant,
    ec.Vendor,
    ct.Transaction_Date,
    ct.Amount,
    ct.Status AS Card_Status,
    ec.Status AS Claim_Status,
    ec.Payment_Method

FROM corporate_card_transactions ct

JOIN expense_claims ec
    ON ct.Employee_ID = ec.Employee_ID
    AND ct.Transaction_Date = ec.Expense_Date
    AND ct.Amount = ec.Amount
    AND LOWER(TRIM(ct.Merchant)) = LOWER(TRIM(ec.Vendor))

WHERE ec.Payment_Method = 'Personal Payment'
  AND ct.Status = 'Settled'
  AND ec.Status = 'Approved';


-- =========================================================
-- QUERY 7: CORPORATE CARD TRANSACTIONS BY STATUS
-- =========================================================

SELECT
    Status,
    COUNT(*) AS Transaction_Count,
    ROUND(SUM(Amount), 2) AS Total_Transaction_Value,
    ROUND(AVG(Amount), 2) AS Average_Transaction_Value

FROM corporate_card_transactions

GROUP BY Status

ORDER BY Transaction_Count DESC;


-- =========================================================
-- QUERY 8: DEPARTMENT-WISE APPROVED EXPENDITURE
-- =========================================================

SELECT
    e.Department,
    COUNT(ec.Claim_ID) AS Approved_Claims,
    ROUND(SUM(ec.Amount), 2) AS Total_Approved_Expense,
    ROUND(AVG(ec.Amount), 2) AS Average_Claim_Value

FROM employees e

JOIN expense_claims ec
    ON e.Employee_ID = ec.Employee_ID

WHERE ec.Status = 'Approved'

GROUP BY e.Department

ORDER BY Total_Approved_Expense DESC;


-- =========================================================
-- QUERY 9: EMPLOYEE-WISE EXCEPTION SUMMARY
-- =========================================================

SELECT
    e.Employee_ID,
    e.Employee_Name,
    e.Department,

    COUNT(DISTINCT CASE
        WHEN ec.Employee_ID = ec.Approver_ID
        THEN ec.Claim_ID
    END) AS Self_Approval_Exceptions,

    COUNT(DISTINCT CASE
        WHEN ec.Status = 'Approved'
        THEN ec.Claim_ID
    END) AS Approved_Claims,

    ROUND(SUM(CASE
        WHEN ec.Status = 'Approved'
        THEN ec.Amount
        ELSE 0
    END), 2) AS Approved_Expense

FROM employees e

LEFT JOIN expense_claims ec
    ON e.Employee_ID = ec.Employee_ID

GROUP BY
    e.Employee_ID,
    e.Employee_Name,
    e.Department

HAVING Self_Approval_Exceptions > 0

ORDER BY Self_Approval_Exceptions DESC;
