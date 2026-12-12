
USE expenselens;

-- 1. Total Approved Expense
SELECT
    ROUND(SUM(Amount), 2) AS Total_Approved_Expense
FROM expense_claims
WHERE Status = 'Approved';


-- 2. Total Approved Claims
SELECT
    COUNT(*) AS Total_Approved_Claims
FROM expense_claims
WHERE Status = 'Approved';


-- 3. Average Approved Claim Value
SELECT
    ROUND(AVG(Amount), 2) AS Average_Claim_Value
FROM expense_claims
WHERE Status = 'Approved';


-- 4. Pending Claims
SELECT
    COUNT(*) AS Pending_Claims
FROM expense_claims
WHERE Status = 'Pending';


-- 5. Rejected Claims
SELECT
    COUNT(*) AS Rejected_Claims
FROM expense_claims
WHERE Status = 'Rejected';


-- 6. Combined KPI Summary
SELECT
    ROUND(SUM(CASE
        WHEN Status = 'Approved' THEN Amount
        ELSE 0
    END), 2) AS Total_Approved_Expense,

    SUM(CASE
        WHEN Status = 'Approved' THEN 1
        ELSE 0
    END) AS Total_Approved_Claims,

    ROUND(AVG(CASE
        WHEN Status = 'Approved' THEN Amount
    END), 2) AS Average_Claim_Value,

    SUM(CASE
        WHEN Status = 'Pending' THEN 1
        ELSE 0
    END) AS Pending_Claims,

    SUM(CASE
        WHEN Status = 'Rejected' THEN 1
        ELSE 0
    END) AS Rejected_Claims

FROM expense_claims;
