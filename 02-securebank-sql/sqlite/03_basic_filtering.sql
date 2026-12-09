-- What are the ten largest withdrawals?
SELECT transaction_id, account_id, transaction_at, amount
FROM transactions
WHERE transaction_type = 'Withdrawal'
ORDER BY amount DESC, transaction_id
LIMIT 10;

-- Which customers live in cities beginning with B?
SELECT customer_id, full_name, city
FROM customers
WHERE city LIKE 'B%'
ORDER BY full_name, customer_id;

-- Which UPI payments fell between ₹2,000 and ₹3,000?
SELECT transaction_id, transaction_at, amount
FROM transactions
WHERE transaction_type = 'UPI' AND amount BETWEEN 2000 AND 3000
ORDER BY transaction_at, transaction_id
LIMIT 25;
