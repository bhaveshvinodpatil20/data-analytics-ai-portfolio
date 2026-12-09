import random
import sqlite3
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "securebank.db"
SEED_SQL = ROOT / "sql" / "02_seed_data.sql"
CITIES = ["Mumbai", "Pune", "Delhi", "Jaipur", "Lucknow", "Bengaluru",
          "Chennai", "Hyderabad", "Kolkata", "Ahmedabad"]
FIRST = ["Aarav", "Aditi", "Ananya", "Arjun", "Dev", "Divya", "Ishaan", "Kavya",
         "Meera", "Neha", "Pranav", "Priya", "Rohan", "Sana", "Vikram"]
LAST = ["Desai", "Gupta", "Iyer", "Joshi", "Khan", "Naik", "Patel", "Rao",
        "Shah", "Sharma", "Singh", "Verma"]
TABLES = {
    "branches": "branch_id branch_name city ifsc_code",
    "customers": "customer_id full_name city email joined_on",
    "employees": "employee_id branch_id full_name role manager_id",
    "accounts": "account_id customer_id branch_id account_number account_type opened_on opening_balance balance",
    "transactions": "transaction_id account_id counterparty_account_id transfer_ref transaction_at transaction_type direction amount channel",
    "loans": "loan_id customer_id branch_id loan_type principal interest_pct status",
    "cards": "card_id account_id card_token card_type status",
}


def make_data():
    rng = random.Random(42)
    branches = [(i, f"SecureBank {city}", city, f"SECB0{i:06d}") for i, city in enumerate(CITIES, 1)]
    customers = [
        (i, f"{rng.choice(FIRST)} {rng.choice(LAST)}", rng.choice(CITIES),
         f"customer{i:04d}@securebank.example", date(2019, 1, 1) + timedelta(days=rng.randrange(1900)))
        for i in range(1, 801)
    ]
    employees = []
    for branch_id, *_ in branches:
        manager = len(employees) + 1
        for role in ("Branch Manager", "Analyst", "Service Officer"):
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
            employees.append((len(employees) + 1, branch_id, name, role,
                              None if role == "Branch Manager" else manager))
    accounts = []
    for i in range(1, 1201):
        owner = i if i <= 800 else rng.randint(1, 800)
        branch = CITIES.index(customers[owner - 1][2]) + 1
        opened = max(customers[owner - 1][4], date(2021, 1, 1) + timedelta(days=rng.randrange(1400)))
        kind = rng.choices(["Savings", "Current", "FD"], [72, 20, 8])[0]
        opening = rng.randrange(12_000, 160_000, 100)
        if i in (1, 2, 3, 4, 5) or i >= 1195:
            kind, opening = "Savings", 500_000
        if i >= 1195:
            opened = date(2025, 12, 1)
        accounts.append([i, owner, branch, f"SB{i:010d}", kind, opened, opening, opening])

    loans = [
        (i, customer, CITIES.index(customers[customer-1][2]) + 1,
         rng.choice(["Home", "Personal", "Education", "Vehicle"]),
         rng.randrange(50_000, 3_000_000, 1000), rng.choice([8.5, 9.75, 11.5, 13.25]),
         rng.choices(["Active", "Closed", "Overdue"], [72, 20, 8])[0])
        for i, customer in enumerate(rng.sample(range(1, 801), 240), 1)
    ]
    non_fd = [row[0] for row in accounts if row[4] != "FD"]
    cards = [
        (i, account, f"TOKEN-SB-{i:05d}", rng.choice(["Debit", "Credit"]),
         rng.choices(["Active", "Blocked", "Expired"], [93, 4, 3])[0])
        for i, account in enumerate(rng.sample(non_fd, 760), 1)
    ]

    routine = [i for i in non_fd if i != 4 and i < 1195]
    events = []
    # Each transfer event posts two balanced ledger lines.
    for i in range(39_500):
        account = rng.choice(routine)
        when = datetime(2025, 1, 1) + timedelta(days=rng.randrange(365),
                   hours=rng.randrange(6, 23), minutes=rng.randrange(60), seconds=rng.randrange(60))
        kind = rng.choices(["Deposit", "Withdrawal", "UPI", "ATM", "Transfer"], [24, 12, 42, 21, 1])[0]
        peer = rng.choice(routine) if kind == "Transfer" else None
        if peer == account:
            peer = routine[(routine.index(account) + 1) % len(routine)]
        events.append((when, account, kind, rng.randrange(100, 5600, 50), peer, False))

    events.extend([
        (datetime(2025, 2, 4, 10), 4, "Deposit", 1800, None, True),
        (datetime(2025, 10, 22, 11), 4, "Withdrawal", 4400, None, True),
        (datetime(2025, 9, 9, 2, 15), 2, "Withdrawal", 175_000, None, True),
        (datetime(2025, 11, 13, 2, 10), 3, "UPI", 4500, None, True),
    ])
    for minute in range(5):
        events.append((datetime(2025, 8, 18, 13, minute), 1, "Withdrawal", 3500, None, True))
    for offset, peer in enumerate(range(1195, 1201)):
        events.append((datetime(2025, 12, 12, 14, offset * 6), 5, "Transfer", 7800, peer, True))

    # Keep every planted event when sizing the ledger to exactly 40,000 lines.
    line_count = sum(2 if event[4] else 1 for event in events)
    while line_count != 40_000:
        if line_count < 40_000:
            events.append((datetime(2025, 12, 31, 16), rng.choice(routine), "Deposit", 950, None, False))
            line_count += 1
        else:
            index = next(i for i, event in enumerate(events) if event[4] is None and not event[5])
            events.pop(index)
            line_count -= 1

    transactions = []
    for when, account, kind, amount, peer, planted in sorted(events):
        balance = accounts[account-1][7]
        if kind != "Deposit" and amount > balance:
            if planted:
                raise ValueError("Planted debit exceeds balance.")
            kind, peer = "Deposit", None
        channel = {"Deposit": "Branch", "Withdrawal": "Branch", "UPI": "Mobile",
                   "ATM": "ATM", "Transfer": "Online"}[kind]
        direction = "Credit" if kind == "Deposit" else "Debit"
        ref = f"TR{len(transactions)+1:07d}" if peer else None
        transactions.append((len(transactions)+1, account, peer, ref, when, kind, direction, amount, channel))
        accounts[account-1][7] += amount if direction == "Credit" else -amount
        if peer:
            accounts[peer-1][7] += amount
            transactions.append((len(transactions)+1, peer, account, ref, when, kind, "Credit", amount, channel))
    # A declined routine transfer became a single deposit, leaving one line to replace.
    for offset in range(40_000 - len(transactions)):
        account = rng.choice(routine)
        when = datetime(2025, 12, 31, 23) + timedelta(seconds=offset)
        accounts[account-1][7] += 950
        transactions.append((len(transactions)+1, account, None, None, when, "Deposit", "Credit", 950, "Branch"))
    return dict(zip(TABLES, (branches, customers, employees, accounts, transactions, loans, cards)))


def sql_value(value):
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, datetime):
        value = value.isoformat(sep=" ")
    return "'" + str(value).replace("'", "''") + "'"


def write_seed(rows):
    with SEED_SQL.open("w", encoding="utf-8", newline="\n") as output:
        output.write("-- Load once after the schema on an empty practice database.\nUSE securebank;\nSTART TRANSACTION;\n")
        for table, columns in TABLES.items():
            for offset in range(0, len(rows[table]), 500):
                values = rows[table][offset:offset+500]
                batch = ",\n".join("(" + ", ".join(map(sql_value, row)) + ")" for row in values)
                output.write(f"INSERT INTO {table} ({', '.join(columns.split())}) VALUES\n{batch};\n")
        output.write("COMMIT;\n")


def build_database(rows=None):
    if rows is None:
        rows = make_data()
    DB.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=DB.parent, suffix=".db", delete=False) as staging:
        path = Path(staging.name)
    try:
        connection = sqlite3.connect(path)
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            schema = Path(__file__).with_name("schema.sqlite.sql").read_text(encoding="utf-8")
            connection.executescript(schema)
            with connection:
                for table, columns in TABLES.items():
                    fields = columns.split()
                    placeholders = ", ".join(["?"] * len(fields))
                    values = (
                        tuple(value.isoformat(sep=" ") if isinstance(value, datetime)
                              else value.isoformat() if isinstance(value, date) else value for value in row)
                        for row in rows[table]
                    )
                    connection.executemany(
                        f"INSERT INTO {table} ({', '.join(fields)}) VALUES ({placeholders})", values
                    )
        finally:
            connection.close()
        path.replace(DB)
    finally:
        path.unlink(missing_ok=True)


def main():
    rows = make_data()
    write_seed(rows)
    build_database(rows)
    print(", ".join(f"{len(records):,} {table}" for table, records in rows.items()))


if __name__ == "__main__":
    main()
