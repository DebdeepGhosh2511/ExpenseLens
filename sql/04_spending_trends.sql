
USE expenselens;

-- 1. Monthly approved spending trend
SELECT
    DATE_FORMAT(Expense_Date, '%Y-%m') AS Month,
    COUNT(*) AS Approved_Claims,
    ROUND(SUM(Amount), 2) AS Total_Spending,
    ROUND(AVG(Amount), 2) AS Average_Claim
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY DATE_FORMAT(Expense_Date, '%Y-%m')
ORDER BY Month;


-- 2. Category-wise approved spending
SELECT
    Category,
    COUNT(*) AS Claim_Count,
    ROUND(SUM(Amount), 2) AS Total_Spending,
    ROUND(AVG(Amount), 2) AS Average_Claim
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY Category
ORDER BY Total_Spending DESC;


-- 3. Top 10 vendors by approved spending
SELECT
    Vendor,
    COUNT(*) AS Claim_Count,
    ROUND(SUM(Amount), 2) AS Total_Spending
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY Vendor
ORDER BY Total_Spending DESC
LIMIT 10;


-- 4. Department-wise approved spending
SELECT
    e.Department,
    COUNT(c.Claim_ID) AS Approved_Claims,
    ROUND(SUM(c.Amount), 2) AS Total_Spending,
    ROUND(AVG(c.Amount), 2) AS Average_Claim
FROM expense_claims c
JOIN employees e
    ON c.Employee_ID = e.Employee_ID
WHERE c.Status = 'Approved'
GROUP BY e.Department
ORDER BY Total_Spending DESC;


-- 5. Payment-method-wise approved spending
SELECT
    Payment_Method,
    COUNT(*) AS Claim_Count,
    ROUND(SUM(Amount), 2) AS Total_Spending
FROM expense_claims
WHERE Status = 'Approved'
GROUP BY Payment_Method
ORDER BY Total_Spending DESC;
