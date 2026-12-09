# Run SecureBank in MySQL Workbench

Use MySQL Server 8.0.16 or later for enforced CHECK constraints. Work in a local practice server where you are authorized to create a database, views, a routine, and a trigger.

## 1. Prepare the seed

From the repository root, run:

```powershell
.\.venv\Scripts\python.exe 02-securebank-sql/src/generate_data.py
```

This writes `sql/02_seed_data.sql` and the SQLite database. The MySQL seed loads once into empty tables.

## 2. Create the schema

1. Open MySQL Workbench. Under **MySQL Connections**, open your local MySQL 8 connection and sign in.
2. Choose **File → Open SQL Script**, select **sql/01_schema.sql**, and click **Open**.
3. Click the lightning bolt for **Execute the selected portion of the script or everything** with no text selected.
4. Refresh the **Schemas** pane. Expand **securebank → Tables** and confirm seven tables are listed. Double-click **securebank** so it becomes the default schema.
5. Take a screenshot of the seven tables and the **Indexes** tab for `transactions`. To see the indexes, right-click `transactions` and choose **Alter Table**, then close the editor without saving any changes.

If you already use a schema named `securebank`, use a separate local connection or rename the practice schema consistently in the schema, seed, and any `USE` statements before executing.

## 3. Load the rows

1. Open **sql/02_seed_data.sql** using **File → Open SQL Script**. Run the entire script with the same lightning bolt.
2. In a new query tab, run:

   ```sql
   USE securebank;
   SELECT COUNT(*) AS customers FROM customers;
   SELECT COUNT(*) AS accounts FROM accounts;
   SELECT COUNT(*) AS ledger_postings FROM transactions;
   ```

3. Check for **800**, **1,200**, and **40,000**. Capture the result grid with the counts and the final success line in **Action Output**.

## 4. Run the exercises

1. Open scripts **03** to **10** from the **sql** folder in order. Check the active schema before running each script.
2. For a single exercise, place the cursor in the SQL statement and use **Query → Execute Current Statement**. For **08_views_procedures.sql**, run the whole tab so Workbench processes the `DELIMITER` directives and creates the routines.
3. Take screenshots of the monthly debit summary from **04**, the running balance from **06**, and the combined score from **09**. The score-4 row should show a **₹1,75,000** debit on **2025-09-09 at 02:15**.
4. Run the first two statements in **10**. Capture **type**, **key**, **rows**, and **Extra** for both. Compare the normal access path with the plan that ignores the transaction date indexes. The optimizer can choose different plans depending on table statistics.

## 5. Check the statement procedure and trigger

Run this statement and capture its result grid:

```sql
CALL account_statement(4, '2025-10-01', '2025-10-31');
```

The October statement should show a **₹4,400** withdrawal. To verify the trigger, execute the following lines individually in the listed order using **Query → Execute Current Statement**. The update should raise an error. Execute **ROLLBACK** afterward.

```sql
START TRANSACTION;
UPDATE accounts SET balance = -1 WHERE account_id = 1;
ROLLBACK;
```

Capture the balance error from **Action Output**.
