-- Who owns each of the 25 largest accounts?
SELECT a.account_number, c.full_name, a.balance
FROM accounts a
INNER JOIN customers c ON c.customer_id = a.customer_id
ORDER BY a.balance DESC, a.account_id
LIMIT 25;

-- How many employees does each branch have, including empty branches?
SELECT b.city, COUNT(e.employee_id) AS employees
FROM branches b
LEFT JOIN employees e ON b.branch_id = e.branch_id
GROUP BY b.branch_id, b.city
ORDER BY b.city;

-- Which manager does each employee report to?
SELECT e.full_name AS employee, e.role, m.full_name AS manager
FROM employees e
LEFT JOIN employees m ON m.employee_id = e.manager_id
ORDER BY e.branch_id, e.employee_id;

-- Who sent and received the latest transfers?
SELECT t.transfer_ref, sender.full_name AS sender, recipient.full_name AS recipient, t.amount
FROM transactions t
JOIN accounts a ON a.account_id = t.account_id
JOIN customers sender ON sender.customer_id = a.customer_id
JOIN accounts p ON p.account_id = t.counterparty_account_id
JOIN customers recipient ON recipient.customer_id = p.customer_id
WHERE t.transaction_type = 'Transfer' AND t.direction = 'Debit'
ORDER BY t.transaction_at DESC, t.transaction_id DESC
LIMIT 20;
