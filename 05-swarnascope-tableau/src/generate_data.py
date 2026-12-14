"""Generate a synthetic jewellery retail dataset for SwarnaScope.

A fictional four-store jewellery chain in Jalgaon district, Maharashtra,
January 2024 - December 2025. Metal rates are illustrative, not market quotes.
Seed 42 makes every run identical.

Outputs (data/raw):
    sales_raw.csv       invoice lines with deliberate data-quality problems
    stores.csv          store reference table
    metal_rates.csv     daily 22K gold, 24K gold, 18K gold and silver rate per gram
    inventory.csv       stock snapshot on 31 Dec 2025
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

DATES = pd.date_range("2024-01-01", "2025-12-31", freq="D")

# ---------------------------------------------------------------- stores
STORES = pd.DataFrame(
    [
        ("ST01", "Jalgaon Flagship", "Jalgaon", 21.0077, 75.5626, "2009-04-14", 0.44),
        ("ST02", "Bhusawal", "Bhusawal", 21.0455, 75.7850, "2014-10-02", 0.23),
        ("ST03", "Chalisgaon", "Chalisgaon", 20.4625, 75.0161, "2017-04-28", 0.18),
        ("ST04", "Jamner", "Jamner", 20.8105, 75.7787, "2021-08-20", 0.15),
    ],
    columns=["store_id", "store_name", "city", "latitude", "longitude", "opened_on", "share"],
)
SALESPEOPLE = {
    "ST01": ["Amit", "Pooja", "Sachin", "Neha", "Rahul"],
    "ST02": ["Kiran", "Swati", "Mahesh"],
    "ST03": ["Ganesh", "Komal", "Vijay"],
    "ST04": ["Sunil", "Priya"],
}

# ---------------------------------------------------------------- metal rates
def path(knots: list[tuple[str, float]], noise: float) -> np.ndarray:
    k = pd.Series({pd.Timestamp(d): v for d, v in knots})
    s = k.reindex(k.index.union(DATES)).interpolate("time").reindex(DATES)
    walk = np.cumsum(rng.normal(0, noise, len(DATES)))
    walk -= pd.Series(walk).rolling(30, min_periods=1).mean().to_numpy()
    return (s.to_numpy() * (1 + walk)).round(0)


gold22 = path(
    [("2024-01-01", 5800), ("2024-04-15", 6700), ("2024-07-20", 6550), ("2024-10-30", 7350),
     ("2024-12-31", 7150), ("2025-04-22", 8950), ("2025-07-15", 9150), ("2025-10-17", 11950),
     ("2025-12-31", 12100)],
    0.0025,
)
silver = path(
    [("2024-01-01", 74), ("2024-05-20", 92), ("2024-10-22", 100), ("2024-12-31", 88),
     ("2025-04-01", 99), ("2025-07-15", 112), ("2025-10-15", 168), ("2025-12-31", 205)],
    0.004,
)
rates = pd.DataFrame(
    {
        "date": DATES.date,
        "gold_24k_per_g": (gold22 / 0.916).round(0),
        "gold_22k_per_g": gold22,
        "gold_18k_per_g": (gold22 * 0.75 / 0.916).round(0),
        "silver_per_g": silver,
    }
)
rates.to_csv(RAW / "metal_rates.csv", index=False)
RATE = rates.set_index(pd.to_datetime(rates["date"]))

# ---------------------------------------------------------------- calendar
FESTIVALS = {
    "2024-04-09": ("Gudi Padwa", 3.0), "2024-05-10": ("Akshaya Tritiya", 5.0),
    "2024-10-12": ("Dussehra", 3.0), "2024-10-29": ("Dhanteras", 6.5),
    "2024-11-01": ("Diwali Padwa", 2.5), "2025-03-30": ("Gudi Padwa", 3.0),
    "2025-04-30": ("Akshaya Tritiya", 5.0), "2025-10-02": ("Dussehra", 3.0),
    "2025-10-18": ("Dhanteras", 6.5), "2025-10-22": ("Diwali Padwa", 2.5),
}
FESTIVALS = {pd.Timestamp(k): v for k, v in FESTIVALS.items()}
PITRU = [("2024-09-17", "2024-10-02"), ("2025-09-07", "2025-09-21")]
KHARMAS = [("2023-12-16", "2024-01-14"), ("2024-12-15", "2025-01-14"), ("2025-12-16", "2026-01-14")]


def in_ranges(d: pd.Timestamp, ranges) -> bool:
    return any(pd.Timestamp(a) <= d <= pd.Timestamp(b) for a, b in ranges)


def wedding_season(d: pd.Timestamp) -> bool:
    return (d.month in (2, 4, 5, 11) or (d.month == 12 and d.day < 15)
            or (d.month == 1 and d.day > 15)) and not in_ranges(d, KHARMAS)


def day_multiplier(d: pd.Timestamp) -> tuple[float, str | None]:
    m = 1.0
    fest = None
    if d in FESTIVALS:
        fest, f = FESTIVALS[d]
        m *= f
    elif any(0 < (fd - d).days <= 3 for fd in FESTIVALS):
        m *= 1.5  # pre-festival bookings
    if d.dayofweek == 6:
        m *= 1.3
    elif d.dayofweek == 5:
        m *= 1.15
    if wedding_season(d):
        m *= 1.35
    if in_ranges(d, PITRU):
        m *= 0.45
    if in_ranges(d, KHARMAS):
        m *= 0.7
    if d.month in (7, 8):
        m *= 0.8
    return m, fest


# ---------------------------------------------------------------- catalogue
CATS = {
    # category: (metal, weight low, weight high, making %, occasions weight)
    "Necklace": ("Gold 22K", 18, 60, 0.14),
    "Mangalsutra": ("Gold 22K", 8, 30, 0.12),
    "Bangles": ("Gold 22K", 12, 40, 0.10),
    "Chain": ("Gold 22K", 6, 25, 0.08),
    "Earrings": ("Gold 22K", 3, 12, 0.14),
    "Ring": ("Gold 22K", 2.5, 8, 0.12),
    "Gold Coin": ("Gold 24K", 1, 10, 0.03),
    "Diamond Jewellery": ("Diamond 18K", 2, 9, 0.18),
    "Silver Articles": ("Silver", 40, 600, 0.10),
    "Silver Anklets": ("Silver", 35, 160, 0.12),
}
OCCASION_MIX = {
    "Wedding": {"Necklace": 24, "Mangalsutra": 18, "Bangles": 18, "Chain": 10, "Earrings": 10,
                "Ring": 8, "Diamond Jewellery": 4, "Silver Articles": 5, "Silver Anklets": 3},
    "Festival": {"Gold Coin": 30, "Chain": 14, "Earrings": 10, "Ring": 10, "Bangles": 8,
                 "Silver Articles": 16, "Silver Anklets": 4, "Necklace": 5, "Diamond Jewellery": 3},
    "Daily Wear": {"Chain": 22, "Earrings": 22, "Ring": 20, "Silver Anklets": 14, "Mangalsutra": 8,
                   "Bangles": 6, "Diamond Jewellery": 5, "Silver Articles": 3},
    "Gift": {"Ring": 22, "Earrings": 18, "Chain": 14, "Gold Coin": 14, "Silver Articles": 16,
             "Diamond Jewellery": 10, "Silver Anklets": 6},
    "Investment": {"Gold Coin": 80, "Silver Articles": 20},
}
TALUKAS = ["Jalgaon", "Bhusawal", "Chalisgaon", "Jamner", "Pachora", "Erandol", "Amalner",
           "Yawal", "Raver", "Muktainagar", "Dharangaon", "Bodwad", "Parola"]
customers = pd.DataFrame({
    "customer_id": [f"C{n:05d}" for n in range(1, 5201)],
    "home_taluka": rng.choice(TALUKAS, 5200, p=np.array(
        [30, 12, 10, 8, 7, 5, 6, 5, 5, 3, 4, 2, 3]) / 100),
})


def pick(d: dict[str, float]) -> str:
    keys = list(d)
    p = np.array(list(d.values()), dtype=float)
    return keys[rng.choice(len(keys), p=p / p.sum())]


def metal_rate(day: pd.Timestamp, metal: str) -> float:
    r = RATE.loc[day]
    return {"Gold 22K": r.gold_22k_per_g, "Gold 24K": r.gold_24k_per_g,
            "Diamond 18K": r.gold_18k_per_g, "Silver": r.silver_per_g}[metal]


# ---------------------------------------------------------------- sales
rows = []
inv_no = 0
seen_customers: set[str] = set()
BASE_INVOICES = 11.5
for day in DATES:
    mult, fest = day_multiplier(day)
    price_drag = (RATE.loc[day].gold_22k_per_g / 6500) ** -0.35
    n_day = rng.poisson(BASE_INVOICES * mult * price_drag)
    # lighter pieces when gold is expensive
    weight_scale = (RATE.loc[day].gold_22k_per_g / 6500) ** -0.45
    for _ in range(n_day):
        inv_no += 1
        st = STORES.sample(1, weights="share", random_state=int(rng.integers(1e9))).iloc[0]
        if fest:
            occ = pick({"Festival": 70, "Investment": 12, "Wedding": 10, "Gift": 8})
        elif wedding_season(day):
            occ = pick({"Wedding": 45, "Daily Wear": 22, "Gift": 15, "Investment": 8, "Festival": 10})
        else:
            occ = pick({"Daily Wear": 42, "Gift": 22, "Wedding": 14, "Investment": 12, "Festival": 10})
        cust = customers.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
        ctype = "Repeat" if cust.customer_id in seen_customers else "New"
        seen_customers.add(cust.customer_id)
        n_lines = int(rng.integers(2, 6)) if occ == "Wedding" else int(rng.choice([1, 1, 1, 2, 2, 3]))
        big = occ == "Wedding" or rng.random() < 0.15
        pay = pick({"UPI": 30, "Cash": 18, "Card": 18, "Old Gold Exchange": 22, "Bank Transfer": 12}
                   if big else {"UPI": 42, "Cash": 26, "Card": 20, "Old Gold Exchange": 10, "Bank Transfer": 2})
        person = rng.choice(SALESPEOPLE[st.store_id])
        offer = fest is not None or (day.month == 10 and day.day > 10)
        for line in range(1, n_lines + 1):
            cat = pick(OCCASION_MIX[occ])
            metal, lo, hi, mk = CATS[cat]
            if cat == "Gold Coin":
                w = float(rng.choice([1, 2, 5, 8, 10], p=[0.22, 0.3, 0.26, 0.1, 0.12]))
            else:
                w = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
                if metal != "Silver":
                    w *= weight_scale
                w = round(max(w, 0.8), 3)
            rate = metal_rate(day, metal)
            metal_value = round(w * rate, 2)
            mk_pct = round(float(np.clip(rng.normal(mk, mk * 0.15), 0.01, 0.30)), 4)
            making = round(metal_value * mk_pct, 2)
            stone = round(float(rng.uniform(18000, 120000)), 0) if metal == "Diamond 18K" else 0.0
            disc_pct = float(rng.choice([0.0, 0.1, 0.15, 0.2, 0.25], p=[0.2, 0.25, 0.25, 0.2, 0.1])) if offer \
                else float(rng.choice([0.0, 0.05, 0.1], p=[0.75, 0.15, 0.1]))
            discount = round(making * disc_pct, 2)
            taxable = metal_value + making + stone - discount
            gst = round(taxable * 0.03, 2)
            cost = round(metal_value * 0.985 + making * 0.42 + stone * 0.74, 2)
            rows.append({
                "invoice_id": f"INV{inv_no:06d}", "line_no": line, "invoice_date": day.date(),
                "store_name": st.store_name, "salesperson": person,
                "customer_id": cust.customer_id, "customer_taluka": cust.home_taluka,
                "customer_type": ctype, "occasion": occ, "festival": fest or "",
                "category": cat, "metal": metal, "purity": metal.split()[-1] if metal != "Silver" else "925",
                "weight_g": w, "rate_per_g": rate, "metal_value": metal_value,
                "making_pct": mk_pct, "making_charges": making, "stone_value": stone,
                "discount": discount, "taxable_value": round(taxable, 2), "gst": gst,
                "invoice_amount": round(taxable + gst, 2), "cost": cost, "payment_mode": pay,
            })

sales = pd.DataFrame(rows)

# ---------------------------------------------------------------- inject quality problems
raw = sales.copy()
raw["invoice_date"] = pd.to_datetime(raw["invoice_date"]).dt.strftime("%Y-%m-%d")
n = len(raw)
idx = rng.permutation(n)
k = int(n * 0.006)
cuts = np.cumsum([0, k, k, k, k, k, k])
# 1 store name variants
raw.loc[idx[cuts[0]:cuts[1]], "store_name"] = raw.loc[idx[cuts[0]:cuts[1]], "store_name"].map(
    lambda s: rng.choice([s.upper(), s.lower() + " ", " " + s]))
# 2 day-first dates from an old billing terminal
sel = idx[cuts[1]:cuts[2]]
raw.loc[sel, "invoice_date"] = pd.to_datetime(raw.loc[sel, "invoice_date"]).dt.strftime("%d-%m-%Y")
# 3 missing weight
raw.loc[idx[cuts[2]:cuts[3]], "weight_g"] = np.nan
# 4 sign errors on weight
raw.loc[idx[cuts[3]:cuts[4]], "weight_g"] *= -1
# 5 category spelling variants
CAT_TYPO = {"Mangalsutra": "Mangal Sutra", "Earrings": "Ear Rings", "Gold Coin": "gold coin",
            "Silver Articles": "Silver Article", "Necklace": "Neckless", "Bangles": "Bangle",
            "Chain": "CHAIN", "Ring": "ring", "Diamond Jewellery": "Diamond Jewelry",
            "Silver Anklets": "Payal"}
sel = idx[cuts[4]:cuts[5]]
raw.loc[sel, "category"] = raw.loc[sel, "category"].map(CAT_TYPO)
# 6 missing payment mode
raw.loc[idx[cuts[5]:cuts[6]], "payment_mode"] = ""
# 7 exact duplicate lines (double sync)
dups = raw.iloc[rng.choice(n, int(n * 0.01), replace=False)]
raw = pd.concat([raw, dups]).sample(frac=1, random_state=SEED).reset_index(drop=True)
raw.to_csv(RAW / "sales_raw.csv", index=False)

STORES.drop(columns="share").to_csv(RAW / "stores.csv", index=False)

# ---------------------------------------------------------------- inventory snapshot
inv = []
snap = pd.Timestamp("2025-12-31")
stock_mix = {"Necklace": 12, "Mangalsutra": 10, "Bangles": 12, "Chain": 16, "Earrings": 16,
             "Ring": 16, "Gold Coin": 6, "Diamond Jewellery": 5, "Silver Articles": 4, "Silver Anklets": 3}
sku = 0
for _, st in STORES.iterrows():
    for _ in range(int(3200 * st.share)):
        sku += 1
        cat = pick(stock_mix)
        metal, lo, hi, _mk = CATS[cat]
        w = float(rng.choice([1, 2, 5, 8, 10])) if cat == "Gold Coin" else \
            round(float(np.exp(rng.uniform(np.log(lo), np.log(hi)))), 3)
        slow = {"Necklace": 260, "Diamond Jewellery": 300, "Bangles": 170, "Mangalsutra": 150,
                "Silver Articles": 200}.get(cat, 95)
        age = int(min(rng.exponential(slow), 900))
        inv.append({
            "sku": f"SKU{sku:05d}", "store_name": st.store_name, "category": cat, "metal": metal,
            "weight_g": w, "received_on": (snap - pd.Timedelta(days=age)).date(),
            "days_in_stock": age, "value_at_snapshot": round(w * metal_rate(snap, metal), 2),
        })
pd.DataFrame(inv).to_csv(RAW / "inventory.csv", index=False)

print(f"clean lines {len(sales):,}  raw lines {len(raw):,}  invoices {sales.invoice_id.nunique():,}")
print(f"inventory {len(inv):,}")
