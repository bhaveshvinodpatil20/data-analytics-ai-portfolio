-- How much debit activity occurred each month?
SELECT SUBSTR(transaction_at, 1, 7) AS month, COUNT(*) AS debit_lines, SUM(amount) AS total_debits
FROM transactions
WHERE direction = 'Debit'
GROUP BY SUBSTR(transaction_at, 1, 7)
ORDER BY month;

-- Which branches manage more than 110 accounts?
SELECT branch_id, COUNT(*) AS accounts, SUM(balance) AS closing_balance
FROM accounts
GROUP BY branch_id
HAVING COUNT(*) > 110
ORDER BY accounts DESC, branch_id;

-- What are the portfolio balances by account type?
SELECT account_type, COUNT(*) AS accounts, SUM(balance) AS closing_balance
FROM accounts
GROUP BY account_type
ORDER BY closing_balance DESC;

-- What is the average amount by channel?
SELECT channel, COUNT(*) AS ledger_lines, ROUND(AVG(amount), 2) AS average_amount
FROM transactions
GROUP BY channel
ORDER BY average_amount DESC;

-- How much principal is held by loan type and status?
SELECT loan_type, status, COUNT(*) AS loans, SUM(principal) AS total_principal
FROM loans
GROUP BY loan_type, status
ORDER BY loan_type, status;

-- Which accounts recorded at least 30 deposits?
SELECT account_id, COUNT(*) AS deposits, SUM(amount) AS total_deposits
FROM transactions
WHERE transaction_type = 'Deposit'
GROUP BY account_id
HAVING COUNT(*) >= 30
ORDER BY deposits DESC, account_id;
