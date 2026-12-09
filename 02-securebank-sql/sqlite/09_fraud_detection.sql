-- Which withdrawals were the third or later within ten minutes?
WITH withdrawal_history AS (
    SELECT transaction_id, transaction_at,
           LAG(transaction_at, 2) OVER (PARTITION BY account_id ORDER BY transaction_at, transaction_id) AS two_back
    FROM transactions
    WHERE transaction_type IN ('Withdrawal', 'ATM') AND direction = 'Debit'
),
rapid AS (
    SELECT transaction_id FROM withdrawal_history WHERE (unixepoch(transaction_at) - unixepoch(two_back)) <= 600
)
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount
FROM transactions t JOIN rapid f ON f.transaction_id = t.transaction_id
ORDER BY t.transaction_at, t.transaction_id;

-- Which debits were at least five times the customer's previous debit average and at least ₹25,000?
WITH customer_debit_history AS (
    SELECT t.transaction_id, t.amount, AVG(t.amount) OVER customer_history AS prior_average,
           COUNT(*) OVER customer_history AS prior_debits
    FROM transactions t JOIN accounts a ON a.account_id = t.account_id
    WHERE t.direction = 'Debit'
    WINDOW customer_history AS (PARTITION BY a.customer_id ORDER BY t.transaction_at, t.transaction_id
                                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
),
large_debit AS (
    SELECT transaction_id FROM customer_debit_history
    WHERE prior_debits >= 5 AND amount >= 25000 AND amount >= 5 * prior_average
)
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount
FROM transactions t JOIN large_debit f ON f.transaction_id = t.transaction_id
ORDER BY t.transaction_at, t.transaction_id;

-- Which postings occurred from 01:00 through 04:59 local time?
WITH odd_hours AS (
    SELECT transaction_id FROM transactions WHERE SUBSTR(transaction_at, 12, 2) BETWEEN '01' AND '04'
)
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount
FROM transactions t JOIN odd_hours f ON f.transaction_id = t.transaction_id
ORDER BY t.transaction_at, t.transaction_id;

-- Which accounts posted after at least 180 days since their previous posting?
WITH account_history AS (
    SELECT transaction_id, transaction_at,
           LAG(transaction_at) OVER (PARTITION BY account_id ORDER BY transaction_at, transaction_id) AS last_at
    FROM transactions
),
dormant AS (
    SELECT transaction_id FROM account_history WHERE (unixepoch(transaction_at) - unixepoch(last_at)) >= 15552000
)
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount
FROM transactions t JOIN dormant f ON f.transaction_id = t.transaction_id
ORDER BY t.transaction_at, t.transaction_id;

-- Which accounts sent transfers to at least four distinct beneficiaries opened within the last 30 days on the same day?
WITH new_recipients AS (
    SELECT t.transaction_id, t.account_id, t.counterparty_account_id,
           SUBSTR(t.transaction_at, 1, 10) AS posting_day
    FROM transactions t JOIN accounts peer ON peer.account_id = t.counterparty_account_id
    WHERE t.transaction_type = 'Transfer' AND t.direction = 'Debit'
      AND (unixepoch(SUBSTR(t.transaction_at, 1, 10)) - unixepoch(peer.opened_on)) BETWEEN 0 AND 2592000
),
bursts AS (
    SELECT account_id, posting_day FROM new_recipients
    GROUP BY account_id, posting_day HAVING COUNT(DISTINCT counterparty_account_id) >= 4
),
new_transfers AS (
    SELECT n.transaction_id FROM new_recipients n JOIN bursts b
    ON n.account_id = b.account_id AND n.posting_day = b.posting_day
)
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount
FROM transactions t JOIN new_transfers f ON f.transaction_id = t.transaction_id
ORDER BY t.transaction_at, t.transaction_id;

-- Which flagged transactions score highest when risk indicators overlap?
WITH withdrawal_history AS (
    SELECT transaction_id, transaction_at,
           LAG(transaction_at, 2) OVER (PARTITION BY account_id ORDER BY transaction_at, transaction_id) AS two_back
    FROM transactions
    WHERE transaction_type IN ('Withdrawal', 'ATM') AND direction = 'Debit'
),
rapid AS (
    SELECT transaction_id FROM withdrawal_history WHERE (unixepoch(transaction_at) - unixepoch(two_back)) <= 600
),
customer_debit_history AS (
    SELECT t.transaction_id, t.amount, AVG(t.amount) OVER customer_history AS prior_average,
           COUNT(*) OVER customer_history AS prior_debits
    FROM transactions t JOIN accounts a ON a.account_id = t.account_id
    WHERE t.direction = 'Debit'
    WINDOW customer_history AS (PARTITION BY a.customer_id ORDER BY t.transaction_at, t.transaction_id
                                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
),
large_debit AS (
    SELECT transaction_id FROM customer_debit_history
    WHERE prior_debits >= 5 AND amount >= 25000 AND amount >= 5 * prior_average
),
odd_hours AS (
    SELECT transaction_id FROM transactions WHERE SUBSTR(transaction_at, 12, 2) BETWEEN '01' AND '04'
),
account_history AS (
    SELECT transaction_id, transaction_at,
           LAG(transaction_at) OVER (PARTITION BY account_id ORDER BY transaction_at, transaction_id) AS last_at
    FROM transactions
),
dormant AS (
    SELECT transaction_id FROM account_history WHERE (unixepoch(transaction_at) - unixepoch(last_at)) >= 15552000
),
new_recipients AS (
    SELECT t.transaction_id, t.account_id, t.counterparty_account_id,
           SUBSTR(t.transaction_at, 1, 10) AS posting_day
    FROM transactions t JOIN accounts peer ON peer.account_id = t.counterparty_account_id
    WHERE t.transaction_type = 'Transfer' AND t.direction = 'Debit'
      AND (unixepoch(SUBSTR(t.transaction_at, 1, 10)) - unixepoch(peer.opened_on)) BETWEEN 0 AND 2592000
),
bursts AS (
    SELECT account_id, posting_day FROM new_recipients
    GROUP BY account_id, posting_day HAVING COUNT(DISTINCT counterparty_account_id) >= 4
),
new_transfers AS (
    SELECT n.transaction_id FROM new_recipients n JOIN bursts b
    ON n.account_id = b.account_id AND n.posting_day = b.posting_day
),
flags AS (
    SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount,
           CASE WHEN f0.transaction_id IS NULL THEN 0 ELSE 1 END AS rapid,
           CASE WHEN f1.transaction_id IS NULL THEN 0 ELSE 1 END AS large_debit,
           CASE WHEN f2.transaction_id IS NULL THEN 0 ELSE 1 END AS odd_hours,
           CASE WHEN f3.transaction_id IS NULL THEN 0 ELSE 1 END AS dormant,
           CASE WHEN f4.transaction_id IS NULL THEN 0 ELSE 1 END AS new_transfers
    FROM transactions t
    LEFT JOIN rapid f0 ON f0.transaction_id = t.transaction_id
    LEFT JOIN large_debit f1 ON f1.transaction_id = t.transaction_id
    LEFT JOIN odd_hours f2 ON f2.transaction_id = t.transaction_id
    LEFT JOIN dormant f3 ON f3.transaction_id = t.transaction_id
    LEFT JOIN new_transfers f4 ON f4.transaction_id = t.transaction_id
),
scored AS (
    SELECT flags.*, 3 * rapid + 3 * large_debit + 1 * odd_hours + 2 * dormant + 3 * new_transfers AS risk_score
    FROM flags
)
SELECT * FROM scored WHERE risk_score > 0
ORDER BY risk_score DESC, transaction_at, transaction_id;
