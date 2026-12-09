-- What is the latest posting for each account?
WITH latest AS (SELECT t.*, ROW_NUMBER() OVER (PARTITION BY account_id ORDER BY transaction_at DESC, transaction_id DESC) AS row_num FROM transactions t) SELECT account_id, transaction_at, transaction_type, amount
FROM latest
WHERE row_num = 1
ORDER BY account_id
LIMIT 30;

-- How do branches rank by closing balance, including ties?
WITH totals AS (SELECT b.city, SUM(a.balance) AS closing_balance FROM branches b JOIN accounts a ON a.branch_id = b.branch_id GROUP BY b.branch_id, b.city) SELECT city, closing_balance, RANK() OVER (ORDER BY closing_balance DESC) AS balance_rank, DENSE_RANK() OVER (ORDER BY closing_balance DESC) AS dense_balance_rank
FROM totals
ORDER BY balance_rank, city;

-- What postings came immediately before and after account 1 activity?
SELECT transaction_id, transaction_at, LAG(transaction_at) OVER w AS previous_at, LEAD(transaction_at) OVER w AS next_at
FROM transactions
WHERE account_id = 1
WINDOW w AS (ORDER BY transaction_at, transaction_id)
ORDER BY transaction_at, transaction_id;

-- How did account 1's balance change with each posting?
SELECT t.transaction_at, t.transaction_id, a.opening_balance + SUM(CASE WHEN t.direction = 'Credit' THEN t.amount ELSE -t.amount END) OVER (ORDER BY t.transaction_at, t.transaction_id ROWS UNBOUNDED PRECEDING) AS running_balance
FROM transactions t
JOIN accounts a ON a.account_id = t.account_id
WHERE t.account_id = 1
ORDER BY t.transaction_at, t.transaction_id;

-- How does account 1's average posting size move over the last five lines?
SELECT transaction_at, transaction_id, amount, ROUND(AVG(amount) OVER (ORDER BY transaction_at, transaction_id ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 2) AS moving_average
FROM transactions
WHERE account_id = 1
ORDER BY transaction_at, transaction_id;

-- What are the balance ranges for each account quartile?
WITH buckets AS (SELECT balance, NTILE(4) OVER (ORDER BY balance, account_id) AS quartile FROM accounts) SELECT quartile, COUNT(*) AS accounts, MIN(balance) AS min_balance, MAX(balance) AS max_balance
FROM buckets
GROUP BY quartile
ORDER BY quartile;
