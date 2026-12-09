-- How does the account and time index serve a monthly statement?
EXPLAIN QUERY PLAN SELECT transaction_at, amount
FROM transactions
WHERE account_id = 1 AND transaction_at >= '2025-08-01' AND transaction_at < '2025-09-01'
ORDER BY transaction_at, transaction_id;

-- What changes when the same statement ignores both transaction time indexes?
EXPLAIN QUERY PLAN SELECT transaction_at, amount
FROM transactions NOT INDEXED
WHERE account_id = 1 AND transaction_at >= '2025-08-01' AND transaction_at < '2025-09-01'
ORDER BY transaction_at, transaction_id;

-- How does wrapping the date in a function affect the access path?
EXPLAIN QUERY PLAN SELECT transaction_at, amount
FROM transactions
WHERE DATE(transaction_at) = '2025-12-12';
