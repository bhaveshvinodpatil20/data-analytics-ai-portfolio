-- Run against a dedicated practice database.
CREATE DATABASE IF NOT EXISTS securebank CHARACTER SET utf8mb4;
USE securebank;

CREATE TABLE branches (
    branch_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_name VARCHAR(80) NOT NULL,
    city VARCHAR(50) NOT NULL,
    ifsc_code CHAR(11) NOT NULL UNIQUE
);

CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(80) NOT NULL,
    city VARCHAR(50) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    joined_on DATE NOT NULL
);

CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_id INT NOT NULL,
    full_name VARCHAR(80) NOT NULL,
    role VARCHAR(30) NOT NULL,
    manager_id INT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id) ON DELETE SET NULL
);

CREATE TABLE accounts (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    branch_id INT NOT NULL,
    account_number VARCHAR(20) NOT NULL UNIQUE,
    account_type ENUM('Savings','Current','FD') NOT NULL DEFAULT 'Savings',
    opened_on DATE NOT NULL,
    opening_balance DECIMAL(14,2) NOT NULL DEFAULT 0 CHECK (opening_balance >= 0),
    balance DECIMAL(14,2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT
);

CREATE TABLE transactions (
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    account_id INT NOT NULL,
    counterparty_account_id INT,
    transfer_ref VARCHAR(20),
    transaction_at DATETIME NOT NULL,
    transaction_type ENUM('Deposit','Withdrawal','Transfer','UPI','ATM') NOT NULL,
    direction ENUM('Credit','Debit') NOT NULL,
    amount DECIMAL(14,2) NOT NULL CHECK (amount > 0),
    channel ENUM('Branch','Mobile','ATM','Online') NOT NULL DEFAULT 'Mobile',
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT,
    FOREIGN KEY (counterparty_account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT,
    CHECK (counterparty_account_id IS NULL OR counterparty_account_id <> account_id),
    CHECK ((transaction_type = 'Transfer' AND counterparty_account_id IS NOT NULL AND transfer_ref IS NOT NULL)
        OR (transaction_type <> 'Transfer' AND counterparty_account_id IS NULL AND transfer_ref IS NULL)),
    UNIQUE (transfer_ref, direction)
);

CREATE TABLE loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    branch_id INT NOT NULL,
    loan_type ENUM('Home','Personal','Education','Vehicle') NOT NULL,
    principal DECIMAL(14,2) NOT NULL CHECK (principal > 0),
    interest_pct DECIMAL(5,2) NOT NULL CHECK (interest_pct > 0 AND interest_pct <= 100),
    status ENUM('Active','Closed','Overdue') NOT NULL DEFAULT 'Active',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id) ON DELETE RESTRICT
);

CREATE TABLE cards (
    card_id INT AUTO_INCREMENT PRIMARY KEY,
    account_id INT NOT NULL,
    card_token VARCHAR(30) NOT NULL UNIQUE,
    card_type ENUM('Debit','Credit') NOT NULL DEFAULT 'Debit',
    status ENUM('Active','Blocked','Expired') NOT NULL DEFAULT 'Active',
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE RESTRICT
);

CREATE INDEX idx_accounts_customer ON accounts(customer_id);
CREATE INDEX idx_accounts_branch ON accounts(branch_id);
CREATE INDEX idx_transactions_account_time ON transactions(account_id, transaction_at, transaction_id);
CREATE INDEX idx_transactions_time ON transactions(transaction_at);
