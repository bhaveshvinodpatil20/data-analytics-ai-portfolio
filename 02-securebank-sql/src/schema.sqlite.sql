CREATE TABLE branches (
    branch_id INTEGER PRIMARY KEY,
    branch_name VARCHAR(80) NOT NULL,
    city VARCHAR(50) NOT NULL,
    ifsc_code CHAR(11) NOT NULL UNIQUE
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name VARCHAR(80) NOT NULL,
    city VARCHAR(50) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    joined_on DATE NOT NULL
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    branch_id INT NOT NULL,
    full_name VARCHAR(80) NOT NULL,
    role VARCHAR(30) NOT NULL,
    manager_id INT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY,
    customer_id INT NOT NULL,
    branch_id INT NOT NULL,
    account_number VARCHAR(20) NOT NULL UNIQUE,
    account_type TEXT NOT NULL DEFAULT 'Savings' CHECK (account_type IN ('Savings','Current','FD')),
    opened_on DATE NOT NULL,
    opening_balance DECIMAL(14,2) NOT NULL DEFAULT 0 CHECK (opening_balance >= 0),
    balance DECIMAL(14,2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT
);

CREATE TABLE transactions (
    transaction_id INTEGER PRIMARY KEY,
    account_id INT NOT NULL,
    counterparty_account_id INT,
    transfer_ref VARCHAR(20),
    transaction_at DATETIME NOT NULL,
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('Deposit','Withdrawal','Transfer','UPI','ATM')),
    direction TEXT NOT NULL CHECK (direction IN ('Credit','Debit')),
    amount DECIMAL(14,2) NOT NULL CHECK (amount > 0),
    channel TEXT NOT NULL DEFAULT 'Mobile' CHECK (channel IN ('Branch','Mobile','ATM','Online')),
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT,
    FOREIGN KEY (counterparty_account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT,
    CHECK (counterparty_account_id IS NULL OR counterparty_account_id <> account_id),
    CHECK ((transaction_type = 'Transfer' AND counterparty_account_id IS NOT NULL AND transfer_ref IS NOT NULL)
        OR (transaction_type <> 'Transfer' AND counterparty_account_id IS NULL AND transfer_ref IS NULL)),
    UNIQUE (transfer_ref, direction)
);

CREATE TABLE loans (
    loan_id INTEGER PRIMARY KEY,
    customer_id INT NOT NULL,
    branch_id INT NOT NULL,
    loan_type TEXT NOT NULL CHECK (loan_type IN ('Home','Personal','Education','Vehicle')),
    principal DECIMAL(14,2) NOT NULL CHECK (principal > 0),
    interest_pct DECIMAL(5,2) NOT NULL CHECK (interest_pct > 0 AND interest_pct <= 100),
    status TEXT NOT NULL DEFAULT 'Active' CHECK (status IN ('Active','Closed','Overdue')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT
);

CREATE TABLE cards (
    card_id INTEGER PRIMARY KEY,
    account_id INT NOT NULL,
    card_token VARCHAR(30) NOT NULL UNIQUE,
    card_type TEXT NOT NULL DEFAULT 'Debit' CHECK (card_type IN ('Debit','Credit')),
    status TEXT NOT NULL DEFAULT 'Active' CHECK (status IN ('Active','Blocked','Expired')),
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT
);

CREATE INDEX idx_accounts_customer ON accounts(customer_id);
CREATE INDEX idx_accounts_branch ON accounts(branch_id);
CREATE INDEX idx_transactions_account_time ON transactions(account_id, transaction_at, transaction_id);
CREATE INDEX idx_transactions_time ON transactions(transaction_at);

-- How many accounts and how much closing balance does each branch manage?
CREATE VIEW branch_account_summary AS
SELECT b.branch_id, b.city, COUNT(a.account_id) AS accounts, COALESCE(SUM(a.balance), 0) AS closing_balance
FROM branches b LEFT JOIN accounts a ON a.branch_id = b.branch_id
GROUP BY b.branch_id, b.city;

-- How can statements show signed amounts and balances after each posting?
CREATE VIEW account_ledger AS
SELECT t.transaction_id, t.account_id, t.transaction_at, t.transaction_type, t.direction, t.amount,
       a.opening_balance + SUM(CASE WHEN t.direction = 'Credit' THEN t.amount ELSE -t.amount END)
           OVER (PARTITION BY t.account_id ORDER BY t.transaction_at, t.transaction_id
                 ROWS UNBOUNDED PRECEDING) AS running_balance
FROM transactions t JOIN accounts a ON a.account_id = t.account_id;
