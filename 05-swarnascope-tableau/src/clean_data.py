"""Clean SwarnaScope raw sales lines and build Tableau-ready CSVs.

Reads data/raw, writes data/clean:
    sales_clean.csv      one row per invoice line, with derived fields
    cleaning_log.csv     every fix, with row counts
    inventory.csv, stores.csv, metal_rates.csv   copied with tidy types
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

log: list[dict] = []


def note(step: str, rows: int, detail: str) -> None:
    log.append({"step": step, "rows_affected": int(rows), "detail": detail})


df = pd.read_csv(RAW / "sales_raw.csv", keep_default_na=False, na_values=[""])
note("load", len(df), "raw invoice lines read")

# 1 exact duplicates from double sync
before = len(df)
df = df.drop_duplicates()
note("drop exact duplicates", before - len(df), "same invoice line synced twice")

# 2 store names
stores = pd.read_csv(RAW / "stores.csv")
canon = {s.lower(): s for s in stores.store_name}
fixed = df.store_name.str.strip().str.lower().map(canon)
note("standardise store names", (fixed != df.store_name).sum(), "case and stray spaces")
df["store_name"] = fixed

# 3 dates: ISO and day-first terminal format
iso = pd.to_datetime(df.invoice_date, format="%Y-%m-%d", errors="coerce")
dayfirst = pd.to_datetime(df.invoice_date, format="%d-%m-%Y", errors="coerce")
note("parse day-first dates", iso.isna().sum(), "dd-mm-yyyy from old billing terminal")
df["invoice_date"] = iso.fillna(dayfirst)
assert df.invoice_date.notna().all()

# 4 categories
CAT_FIX = {"mangal sutra": "Mangalsutra", "ear rings": "Earrings", "gold coin": "Gold Coin",
           "silver article": "Silver Articles", "neckless": "Necklace", "bangle": "Bangles",
           "chain": "Chain", "ring": "Ring", "diamond jewelry": "Diamond Jewellery",
           "payal": "Silver Anklets"}
valid = {"Necklace", "Mangalsutra", "Bangles", "Chain", "Earrings", "Ring", "Gold Coin",
         "Diamond Jewellery", "Silver Articles", "Silver Anklets"}
bad = ~df.category.isin(valid)
df.loc[bad, "category"] = df.loc[bad, "category"].str.strip().str.lower().map(CAT_FIX)
note("standardise categories", bad.sum(), "spelling variants such as Neckless, Payal")
assert df.category.isin(valid).all()

# 5 weight: sign errors and missing values recovered from metal value / rate
neg = df.weight_g < 0
df.loc[neg, "weight_g"] = -df.loc[neg, "weight_g"]
note("fix negative weights", neg.sum(), "sign error")
miss = df.weight_g.isna()
df.loc[miss, "weight_g"] = (df.loc[miss, "metal_value"] / df.loc[miss, "rate_per_g"]).round(3)
note("recover missing weights", miss.sum(), "metal_value / rate_per_g")

# 6 payment mode
miss = df.payment_mode.isna()
df.loc[miss, "payment_mode"] = "Unknown"
note("label missing payment mode", miss.sum(), "kept as Unknown, not guessed")

# derived fields for Tableau
df["gross_profit"] = (df.taxable_value - df.cost).round(2)
df["metal_group"] = np.where(df.metal == "Silver", "Silver",
                             np.where(df.metal == "Diamond 18K", "Diamond", "Gold"))
df["year"] = df.invoice_date.dt.year
df["month"] = df.invoice_date.dt.to_period("M").dt.to_timestamp()
df["weekday"] = df.invoice_date.dt.day_name()
df = df.merge(stores[["store_name", "city", "latitude", "longitude"]], on="store_name", how="left")
df = df.sort_values(["invoice_date", "invoice_id", "line_no"])
df["invoice_date"] = df.invoice_date.dt.date
df["month"] = df.month.dt.date
df.to_csv(CLEAN / "sales_clean.csv", index=False)
note("write", len(df), "clean invoice lines")

for name in ("inventory.csv", "stores.csv", "metal_rates.csv"):
    pd.read_csv(RAW / name).to_csv(CLEAN / name, index=False)

pd.DataFrame(log).to_csv(CLEAN / "cleaning_log.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
