-- How much debit activity occurred each month?
SELECT SUBSTR(transaction_at, 1, 7) AS month, COUNT(*) AS debit_lines, SUM(amount) AS total_debits
FROM transactions
WHERE direction = 'Debit'
GROUP BY SUBSTR(transaction_at, 1, 7)
ORDER BY month;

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
