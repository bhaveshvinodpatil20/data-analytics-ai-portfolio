-- Which accounts exceed the average closing balance of their branch?
SELECT a.account_number, a.branch_id, a.balance
FROM accounts a
WHERE a.balance > (SELECT AVG(p.balance) FROM accounts p WHERE p.branch_id = a.branch_id)
ORDER BY a.balance DESC, a.account_id
LIMIT 25;

-- Which customers hold both a fixed deposit and a current account?
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = c.customer_id AND a.account_type = 'FD') AND EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = c.customer_id AND a.account_type = 'Current')
ORDER BY c.customer_id;

-- Which branches have above-average closing exposure?
WITH totals AS (SELECT branch_id, SUM(balance) AS closing_balance FROM accounts GROUP BY branch_id) SELECT b.city, t.closing_balance
FROM totals t
JOIN branches b ON b.branch_id = t.branch_id
WHERE t.closing_balance > (SELECT AVG(closing_balance) FROM totals)
ORDER BY t.closing_balance DESC;

-- Which months had no activity for account 4?
WITH RECURSIVE months AS (SELECT 1 AS month_number UNION ALL SELECT month_number + 1 FROM months WHERE month_number < 12), activity AS (SELECT CAST(SUBSTR(transaction_at, 6, 2) AS INTEGER) AS month_number, COUNT(*) AS ledger_lines FROM transactions WHERE account_id = 4 GROUP BY CAST(SUBSTR(transaction_at, 6, 2) AS INTEGER)) SELECT m.month_number, COALESCE(a.ledger_lines, 0) AS ledger_lines
FROM months m
LEFT JOIN activity a ON a.month_number = m.month_number
ORDER BY m.month_number;
