-- How many accounts and how much closing balance does each branch manage?
CREATE OR REPLACE VIEW branch_account_summary AS
SELECT b.branch_id, b.city, COUNT(a.account_id) AS accounts, COALESCE(SUM(a.balance), 0) AS closing_balance
FROM branches b LEFT JOIN accounts a ON a.branch_id = b.branch_id
GROUP BY b.branch_id, b.city;

-- How can statements show signed amounts and balances after each posting?
CREATE OR REPLACE VIEW account_ledger AS
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount,
       a.opening_balance + SUM(CASE WHEN t.direction = 'Credit' THEN t.amount ELSE -t.amount END)
           OVER (PARTITION BY t.account_id ORDER BY t.transaction_at, t.transaction_id
                 ROWS UNBOUNDED PRECEDING) AS running_balance
FROM transactions t JOIN accounts a ON a.account_id = t.account_id;
-- How can an analyst request a statement for one account and inclusive date range?
DROP PROCEDURE IF EXISTS account_statement;
DELIMITER $
CREATE PROCEDURE account_statement(IN p_account INT, IN p_start DATE, IN p_end DATE)
BEGIN
    IF p_start IS NULL OR p_end IS NULL OR p_start > p_end THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid statement date range';
    END IF;
    SELECT transaction_at, transaction_type, direction, amount, running_balance
    FROM account_ledger
    WHERE account_id = p_account AND transaction_at >= p_start
      AND transaction_at < DATE_ADD(p_end, INTERVAL 1 DAY)
    ORDER BY transaction_at, transaction_id;
END$$

-- How can updates that overdraw an account be rejected with a clear message?
DROP TRIGGER IF EXISTS prevent_negative_balance$$
CREATE TRIGGER prevent_negative_balance BEFORE UPDATE ON accounts
FOR EACH ROW
BEGIN
    IF NEW.balance < 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Account balance cannot be negative';
    END IF;
END$$
DELIMITER ;

-- What does the stored statement show for account 1 in August?
CALL account_statement(1, '2025-08-01', '2025-08-31');

-- Which branches lead the portfolio by closing balance?
SELECT *
FROM branch_account_summary
ORDER BY closing_balance DESC, branch_id;

-- What does the October ledger for account 4 show?
SELECT transaction_at, transaction_type, direction, amount, running_balance
FROM account_ledger
WHERE account_id = 4 AND transaction_at >= '2025-10-01' AND transaction_at < '2025-11-01'
ORDER BY transaction_at, transaction_id;
