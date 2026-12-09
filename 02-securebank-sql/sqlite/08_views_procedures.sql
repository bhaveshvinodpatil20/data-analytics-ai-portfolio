-- Which branches lead the portfolio by closing balance?
SELECT *
FROM branch_account_summary
ORDER BY closing_balance DESC, branch_id;

-- What does the October ledger for account 4 show?
SELECT transaction_at, transaction_type, direction, amount, running_balance
FROM account_ledger
WHERE account_id = 4 AND transaction_at >= '2025-10-01' AND transaction_at < '2025-11-01'
ORDER BY transaction_at, transaction_id;
