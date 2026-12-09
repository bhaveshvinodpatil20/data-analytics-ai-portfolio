# SecureBank — Digital Banking Database & Financial Analytics System

![MySQL](https://img.shields.io/badge/MySQL-8-4479A1)
![SQLite](https://img.shields.io/badge/SQLite-003B57)
![Streamlit](https://img.shields.io/badge/Streamlit-D8394C)

## Business Problem

Banking teams need a consistent ledger for account statements and branch reporting. Risk analysts also need to explain why a posting deserves review. SecureBank models those workflows for a sample Indian banking network and lets analysts inspect the SQL behind each result.

## Dataset

The synthetic dataset covers 2025 in India Standard Time. It contains 10 branches, 800 customers, 30 employees, 1,200 accounts, 40,000 ledger postings, 240 loans, and 760 cards. Branches have IFSC-like codes and cards use synthetic tokens. The data script uses seed 42 and writes the same records to a batched MySQL seed and a SQLite file.

Each ledger row is one posting. A transfer creates one debit and one credit tied by a reference, so transfer counts use the debit leg only. Opening balances precede the 2025 ledger or start when an account opens during 2025. Closing balance equals opening balance plus credits less debits.

## Architecture

```mermaid
flowchart LR
    seed["Python data script"] --> inserts["Batched MySQL seed"]
    seed --> sqlite["SQLite practice database"]
    ddl["MySQL 8 schema"] --> mysql["MySQL Workbench"]
    inserts --> mysql
    sqlite --> sql["Query Explorer and Fraud Monitor"]
    sqlite --> sandbox["Read-only SELECT runner"]
```

### Entity relationships

```mermaid
erDiagram
    BRANCHES ||--o{ EMPLOYEES : employs
    EMPLOYEES o|--o{ EMPLOYEES : manages
    CUSTOMERS ||--o{ ACCOUNTS : owns
    BRANCHES ||--o{ ACCOUNTS : services
    ACCOUNTS ||--o{ TRANSACTIONS : posts
    ACCOUNTS o|--o{ TRANSACTIONS : "is counterparty for"
    CUSTOMERS ||--o{ LOANS : borrows
    BRANCHES ||--o{ LOANS : administers
    ACCOUNTS ||--o{ CARDS : has
```

### Fund transfer sequence

```mermaid
sequenceDiagram
    actor Customer
    participant Service as Banking service
    participant DB as Banking database
    Customer->>Service: Request a transfer
    Service->>DB: BEGIN
    Service->>DB: Lock both accounts in account ID order
    Service->>DB: Validate balance and debit sender
    alt Debit succeeds
        Service->>DB: Credit recipient
        Service->>DB: Write the two linked postings
        alt Credit and postings succeed
            Service->>DB: COMMIT
            Service-->>Customer: Confirm transfer
        else Credit or posting fails
            Service->>DB: ROLLBACK
            Service-->>Customer: Report failure
        end
    else Validation or debit fails
        Service->>DB: ROLLBACK
        Service-->>Customer: Report failure
    end
```

## Step-by-step workflow

1. **Create the schema.** Define keys, relationships, amount constraints, and indexes so records stay consistent and statements can filter by account and date.

   *Screenshot placeholder for the Workbench table list and account indexes.*

2. **Build both data stores.** Use the same seeded records in MySQL and SQLite so practice results can be compared across engines.

   *Screenshot placeholder for the data script and row counts.*

3. **Work through the SQL examples.** Start with filters and aggregates, then use joins, windows, and CTEs to explain branch activity and ledger balances.

   *Screenshot placeholder for a running account balance.*

4. **Inspect MySQL routines and plans.** Use the statement procedure, trigger, and paired plans to see how account rules and indexing affect database work.

   *Screenshot placeholder for indexed and unindexed EXPLAIN outputs.*

5. **Review suspicious transactions.** Use account history, prior debit averages, posting times, and beneficiary age to prioritize cases with explainable rules.

   *Screenshot placeholder for the Fraud Monitor and risk distribution.*

6. **Explore the data in the Hub.** Select a business question or run a read-only SELECT to test a follow-up without changing the practice ledger.

   *Screenshot placeholder for the Query Explorer and result table.*

## Key Insights

- The rules flagged **12 of 40,000 postings** across **5 accounts**. Nine postings scored 3, and one scored 4.
- The highest score came from a **₹1,75,000 withdrawal at 02:15** on 9 September. It met both the large-debit and odd-hours conditions.
- One account transferred **₹46,800** to **six recently opened accounts** on 12 December. Another resumed posting after **260 days** without activity in the ledger.
- Savings held **₹4,44,88,800** across **869 accounts**. Kolkata led branch closing balances at **₹70,65,150**.
- January led monthly debit volume by value with **₹72,64,900** over **2,558 posts**. The full dataset contained **381 paired transfers**.

## How to run locally

Run these commands from the repo root using the existing Python 3.11 environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe 02-securebank-sql/src/generate_data.py
.\.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

The Hub builds `data/securebank.db` when it is missing. Run the script explicitly to also write the MySQL seed. Use the [MySQL Workbench guide](MYSQL_RUN_GUIDE.md) to load MySQL and run the scripts in order.

## Live Demo

[Open the local Analytics Hub](http://localhost:8501) once Streamlit starts and choose **SecureBank SQL**. Hosted demo coming soon.

## Skills demonstrated

- Relational modeling, integrity constraints, and indexed access paths
- Joins, conditional aggregation, window functions, and recursive CTEs
- Views, a parameterized account statement procedure, and a balance trigger
- Double-sided transfer accounting and reconciliation
- Explainable risk scoring and read-only data exploration

## What I learned

The data grain changes how I count activity. Both entries belong in the ledger, and the debit leg represents the transfer when measuring how many transfers were sent. Risk rules need similarly precise definitions. A large debit compares with the customer's earlier debits, so the posting under review cannot raise its own baseline.

## Interview Questions

1. **What is the ledger grain?** One posting for one account. A transfer has two postings with a shared reference.
2. **Why keep a foreign key on the counterparty?** It validates the recipient or sender account for the opposite transfer leg. It is optional for non-transfer postings.
3. **When would you use LEFT JOIN?** When you need every account or branch on the left even if it has no matching card or employee.
4. **How does HAVING differ from WHERE?** WHERE filters input rows. HAVING filters aggregate results after grouping.
5. **How do RANK and DENSE_RANK handle ties?** They both give tied values the same rank. RANK skips positions after ties, while DENSE_RANK continues without gaps.
6. **How do you reconstruct the balance after a posting?** Add the cumulative signed amount to the opening balance. Use timestamp and transaction ID to order ties consistently.
7. **Why can a composite index help a statement?** The account equality narrows the index, and the time range reads a contiguous set of that account's postings.
8. **Where is a recursive CTE useful here?** It creates a 12-month calendar so an account activity report can show months with zero postings.
9. **Why put both transfer legs in one database transaction?** A failure can roll back both balance changes and both ledger postings.
10. **Why combine fraud rules into a score?** It gives reviewers a consistent way to prioritize overlapping signals while preserving which rules fired.

## Authors

- Bhavesh Patil
- Raj Patil
