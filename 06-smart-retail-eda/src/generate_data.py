"""Create three repeatable retail CSVs for the 2023–2025 simulation."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
CITIES = {
    1: ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"],
    2: ["Jaipur", "Indore", "Lucknow", "Kochi", "Nagpur", "Surat", "Coimbatore", "Bhubaneswar"],
    3: ["Satara", "Dharwad", "Rewa", "Churu", "Balangir", "Beed", "Kasaragod", "Chitradurga"],
}
# Median price, typical weight and warranty are different for each product family.
CATALOGUE = {
    "Electronics": {
        "Smartphones": (18500, 0.19, 12), "Laptops": (51000, 1.75, 24),
        "Audio": (2800, 0.32, 12), "TVs": (29500, 9.0, 24),
        "Accessories": (900, 0.20, 6),
    },
    "Fashion": {
        "Tops": (850, 0.24, 0), "Denim": (1500, 0.55, 0),
        "Footwear": (1750, 0.75, 0), "Ethnic Wear": (2000, 0.42, 0),
        "Bags": (1100, 0.38, 0),
    },
    "Home": {
        "Kitchenware": (1300, 0.9, 6), "Bedding": (1600, 1.3, 0),
        "Decor": (1050, 0.6, 0), "Small Appliances": (3900, 2.5, 18),
        "Furniture": (10200, 13.0, 18),
    },
}
BRANDS = {
    "Electronics": ["CircuitOne", "VoltBridge", "PulseWave", "NexVista", "PixelForge", "Arka Devices"],
    "Fashion": ["Cotton Lane", "Thread Street", "Indigo Loom", "Hill Stitch", "Mogra Studio", "Kora Atelier"],
    "Home": ["Everyday Nest", "Mitti House", "Clay & Oak", "Urban Nook", "Aangan Living", "Studio Teak"],
}
MEMBERSHIPS = ["Silver", "Gold", "Platinum"]
CATEGORIES = list(CATALOGUE)
FESTIVE_MONTHS = (10, 11)
START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2025-12-31")
MONTHS = pd.date_range(START, END, freq="MS")


def make_customers(rng):
    rows = []
    for index in range(5000):
        tier = int(rng.choice([1, 2, 3], p=[0.44, 0.37, 0.19]))
        joined = START - pd.Timedelta(days=int(rng.integers(0, 730))) if rng.random() < 0.65 else (
            START + pd.Timedelta(days=int(rng.integers(0, (END - START).days + 1))))
        rows.append((f"C{index + 1:05d}", rng.choice(["Woman", "Man", "Non-binary", "Prefer not to say"],
                                                      p=[0.48, 0.48, 0.02, 0.02]),
                     int(np.clip(round(rng.normal(36, 12)), 18, 76)), rng.choice(CITIES[tier]),
                     tier, joined, rng.choice(MEMBERSHIPS, p=[0.67, 0.26, 0.07]),
                     rng.choice(["Search", "Social", "Referral", "Walk-in"], p=[0.32, 0.31, 0.21, 0.16])))
    return pd.DataFrame(rows, columns="customer_id gender age city city_tier signup_date membership acquisition_channel".split())


def make_products(rng):
    rows = []
    for index in range(400):
        category = CATEGORIES[index % len(CATEGORIES)]
        family = rng.choice(list(CATALOGUE[category]))
        typical_price, typical_weight, usual_warranty = CATALOGUE[category][family]
        brand_index = int(rng.choice(6, p=[0.18, 0.17, 0.22, 0.21, 0.12, 0.10]))
        tier = ["Value", "Midrange", "Premium"][brand_index // 2]
        rating = round(float(np.clip(rng.normal(3.9 + 0.16 * (brand_index // 2), 0.32), 2.6, 4.9)), 1)
        warranty = int(rng.choice([6, 12, 18, 24, 36], p=[0.10, 0.35, 0.14, 0.29, 0.12])) if usual_warranty >= 12 else usual_warranty
        price = (typical_price * (0.78, 1.0, 1.58)[brand_index // 2] *
                 (1 + 0.013 * warranty) * (1 + 0.24 * (rating - 4)) * rng.lognormal(0, 0.23))
        if tier == "Premium" and family in ("Laptops", "TVs", "Furniture") and rng.random() < 0.26:
            price *= rng.uniform(1.75, 3)
        mrp = int(max(199, round(price / 100) * 100 - 1))
        rows.append((f"P{index + 1:04d}", category, family, BRANDS[category][brand_index], tier, mrp,
                     round(mrp * rng.uniform(0.46, 0.69), 2), rating,
                     int(rng.lognormal(4.8, 1.3)), warranty,
                     round(typical_weight * rng.lognormal(0, 0.3), 2), int(rng.integers(2019, 2023))))
    return pd.DataFrame(rows, columns=("product_id category sub_category brand brand_tier mrp cost rating "
                                       "rating_count warranty_months weight_kg launch_year").split())


def make_orders(rng, customers, products):
    rows, order_number = [], 0
    sku_weights = np.array([item.mrp ** -0.20 for item in products.itertuples()])
    catalog = list(products.itertuples(index=False))
    category_masks = {category: products["category"].eq(category).to_numpy() for category in CATEGORIES}
    for customer in customers.itertuples(index=False):
        preferred = rng.choice(CATEGORIES)
        favorite_channel = rng.choice(["Online", "Store", "App"], p=[0.34, 0.30, 0.36])
        weights = sku_weights * np.where(category_masks[preferred], 3, 1)
        weights /= weights.sum()
        activity = rng.lognormal(-0.10, 0.65) * {"Silver": 0.85, "Gold": 1.25, "Platinum": 1.70}[customer.membership]
        disengage = rng.random() < 0.48
        tolerance = rng.uniform(0.58, 1.08) if disengage else rng.uniform(1.28, 2.35)
        loyalty, previous_purchase, months_since_signup = 1.0, None, 0
        planned_slowdown = int(rng.integers(4, 26)) if disengage else 100
        business = rng.random() < 0.025
        for month in MONTHS:
            month_end = month + pd.offsets.MonthEnd(0)
            if month_end < customer.signup_date:
                continue
            months_since_signup += 1
            gap = (month - previous_purchase).days if previous_purchase is not None else 0
            # Early warning signals appear before the final purchase.
            if months_since_signup >= planned_slowdown:
                loyalty *= 0.89 if gap <= 90 else 0.78
            if loyalty < 0.16:
                break
            festive = month.month in FESTIVE_MONTHS
            count = rng.poisson(0.192 * activity * loyalty * (1.48 if festive else 1) *
                                (1 + 0.12 * (month.year - 2023)))
            if months_since_signup == 1 and customer.signup_date >= START and rng.random() < 0.68:
                count += 1
            first_day = max(month, customer.signup_date)
            days = np.sort(rng.integers(0, (month_end - first_day).days + 1, size=count))
            for day in days:
                if loyalty < 0.16:
                    break
                when = first_day + pd.Timedelta(days=int(day))
                previous_purchase = when
                order_number += 1
                channel = favorite_channel if rng.random() < 0.68 else rng.choice(["Online", "Store", "App"])
                payment = rng.choice(["UPI", "Card", "Cash", "EMI"], p=[0.55, 0.26, 0.15, 0.04])
                if channel != "Store" and payment == "Cash":
                    payment = "Cash on delivery"
                delay = 0 if channel == "Store" else max(1, int(rng.poisson(1.25 + 0.95 * customer.city_tier)))
                if delay and rng.random() < 0.055:
                    delay += int(rng.integers(4, 12))
                line_count = int(rng.choice([1, 2, 3], p=[0.67, 0.27, 0.06]))
                for sku in rng.choice(len(catalog), size=line_count, replace=False, p=weights):
                    product = catalog[sku]
                    discount = np.clip(rng.beta(2.0, 7.0) * 31 + (10 if festive else 0) +
                                       (3 if channel == "App" else 0) + (3 if customer.membership == "Platinum" else 0),
                                       0, 45)
                    quantity = int(rng.choice([1, 2, 3, 4], p=[0.77, 0.16, 0.05, 0.02]))
                    if business and rng.random() < 0.24:
                        quantity = int(rng.integers(12, 61))
                    elif rng.random() < discount / 170:
                        quantity += 1
                    satisfaction = int(np.clip(round(rng.normal(product.rating + 0.35 - max(delay - 3, 0) * 0.18
                                                               - (1 - loyalty) * 0.37, 0.72)), 1, 5))
                    log_odds = (-3.45 + 0.34 * max(0, delay - 3) + 0.84 * max(0, 4 - satisfaction)
                                + 0.48 * (product.category == "Fashion") + 0.35 * (channel != "Store")
                                + 0.65 * (1 - loyalty))
                    returned = int(rng.random() < 1 / (1 + np.exp(-log_odds)))
                    if returned:
                        loyalty *= tolerance / (tolerance + 0.19 + 0.018 * delay)
                    reason = ""
                    if returned:
                        reason = rng.choice(["Size or fit", "Changed mind", "Quality issue"]) if product.category == "Fashion" else (
                            rng.choice(["Late delivery", "Damaged", "Changed mind"]) if delay >= 7 else
                            rng.choice(["Defective", "Does not match expectations", "Changed mind"]))
                    discount = round(float(discount), 2)
                    rows.append((f"O{order_number:06d}", when, customer.customer_id, product.product_id,
                                 quantity, round(product.mrp * (1 - discount / 100), 2), discount,
                                 channel, payment, delay, returned, reason, satisfaction))
    return pd.DataFrame(rows, columns=("order_id order_date customer_id product_id quantity selling_price discount_pct "
                                       "channel payment_mode delivery_days returned return_reason customer_rating").split())


def add_missing(frame, columns, rng):
    for column in columns:
        selected = rng.choice(frame.index, size=round(0.02 * len(frame)), replace=False)
        frame.loc[selected, column] = pd.NA


def main():
    rng = np.random.default_rng(42)
    DATA.mkdir(parents=True, exist_ok=True)
    customers = make_customers(rng)
    products = make_products(rng)
    orders = make_orders(rng, customers, products)
    # Record when the return is known so past snapshots cannot use later outcomes.
    return_wait = 3 + orders["order_id"].str[1:].astype(int).mod(10)
    orders["return_recorded_date"] = (orders["order_date"] + pd.to_timedelta(
        orders["delivery_days"] + return_wait, unit="D")).where(orders["returned"].eq(1))
    add_missing(customers, ["age", "acquisition_channel"], rng)
    add_missing(products, ["rating", "weight_kg"], rng)
    add_missing(orders, ["customer_rating", "delivery_days", "payment_mode"], rng)
    duplicates = orders.sample(n=round(0.02 * len(orders)), random_state=42)
    orders = pd.concat([orders, duplicates], ignore_index=True).sample(frac=1, random_state=42)
    for name, frame in (("customers", customers), ("products", products), ("orders", orders)):
        frame.to_csv(DATA / f"{name}.csv", index=False, date_format="%Y-%m-%d")
        print(f"{name}: {len(frame):,} rows")


if __name__ == "__main__":
    main()
