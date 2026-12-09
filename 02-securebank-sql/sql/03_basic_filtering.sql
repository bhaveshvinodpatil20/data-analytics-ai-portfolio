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

-- Which branches serve Mumbai, Pune, or Ahmedabad?
SELECT branch_name, city, ifsc_code
FROM branches
WHERE city IN ('Mumbai', 'Pune', 'Ahmedabad')
ORDER BY city;

-- Which customer accounts have under ₹10,000 in closing balance?
SELECT account_number, account_type, balance
FROM accounts
WHERE balance < 10000
ORDER BY balance, account_id
LIMIT 25;

-- Which cards need operational review?
SELECT card_token, card_type, status
FROM cards
WHERE status IN ('Blocked', 'Expired')
ORDER BY status, card_token;
