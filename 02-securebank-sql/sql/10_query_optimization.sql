-- Compare key, type, rows and Extra for the first two plans.
-- The normal plan can narrow the search by account and time in one index.
-- IGNORE INDEX exposes the comparison without modifying the schema.
-- Depending on statistics, MySQL can choose an alternate index or a scan.
-- A half-open date range can use an index range. DATE(transaction_at) usually cannot.

-- How does the account and time index serve a monthly statement?
EXPLAIN SELECT transaction_at, amount
FROM transactions
WHERE account_id = 1 AND transaction_at >= '2025-08-01' AND transaction_at < '2025-09-01'
ORDER BY transaction_at, transaction_id;

-- What changes when the same statement ignores both transaction time indexes?
EXPLAIN SELECT transaction_at, amount
FROM transactions IGNORE INDEX (idx_transactions_account_time, idx_transactions_time)
WHERE account_id = 1 AND transaction_at >= '2025-08-01' AND transaction_at < '2025-09-01'
ORDER BY transaction_at, transaction_id;

-- Can a range use the time index for a cross-account report?
EXPLAIN SELECT transaction_at, amount
FROM transactions
WHERE transaction_at >= '2025-12-01' AND transaction_at < '2026-01-01';

-- How does wrapping the date in a function affect the access path?
EXPLAIN SELECT transaction_at, amount
FROM transactions
WHERE DATE(transaction_at) = '2025-12-12';

-- Which index supports looking up a single account number?
EXPLAIN SELECT account_id, balance
FROM accounts
WHERE account_number = 'SB0000000001';

-- Which access paths support a branch's accounts and their customers?
EXPLAIN SELECT a.account_number, c.full_name
FROM accounts a
JOIN customers c ON c.customer_id = a.customer_id
WHERE a.branch_id = 1;
