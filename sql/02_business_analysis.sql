
USE expenselens;

-- QUERY 1: Department-wise Expense Analysis

SELECT
    e.Department,
    COUNT(c.Claim_ID) AS Total_Claims,
    ROUND(SUM(c.Amount), 2) AS Total_Expense,
    ROUND(AVG(c.Amount), 2) AS Average_Claim

FROM employees e

JOIN expense_claims c
    ON e.Employee_ID = c.Employee_ID

WHERE c.Status = 'Approved'

GROUP BY e.Department

ORDER BY Total_Expense DESC;

SELECT 1 AS test_value;