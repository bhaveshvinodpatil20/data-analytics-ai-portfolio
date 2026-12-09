import numpy as np
import pandas as pd

from project import CATALOG, COLUMNS, CUSTOMER_TYPES, DATA, FESTIVE_MONTHS, PAYMENT_MODES, STORES


def make_orders(rng, line_count=12_000):
    dates = pd.date_range("2024-01-01", "2025-12-31")
    weights = np.where(dates.dayofweek >= 5, 1.35, 1.0)
    weights *= np.where(dates.month.isin(FESTIVE_MONTHS), 1.55, 1.0)
    weights *= np.where(dates.year == 2025, 1.13, 1.0)
    store_weights = {"North": 1.10, "South": 1.30, "East": 0.69, "West": 1.53, "Central": 0.82}
    stores = list(STORES)
    store_probabilities = np.array([store_weights[STORES[key][0]] for key in stores])
    category_weights = np.repeat([0.18, 0.20, 0.09, 0.10, 0.10, 0.13, 0.15, 0.05], 3)
    category_weights /= category_weights.sum()
    products = [(category, name, price) for category, items in CATALOG.items() for name, price in items]
    rows = []
    order_number = 0

    while len(rows) < line_count:
        order_number += 1
        day = pd.Timestamp(rng.choice(dates.to_numpy(), p=weights / weights.sum()))
        store = rng.choice(stores, p=store_probabilities / store_probabilities.sum())
        region, city = STORES[store]
        customer = int(rng.integers(1, 2401))
        customer_type = CUSTOMER_TYPES[min((customer - 1) // 800, 2)]
        payment = rng.choice(PAYMENT_MODES, p=[0.56, 0.20, 0.19, 0.05])
        basket_size = min(int(rng.choice([1, 2, 3, 4], p=[0.27, 0.39, 0.25, 0.09])), line_count - len(rows))
        selection = rng.choice(len(products), basket_size, replace=False, p=category_weights)
        for product_index in selection:
            category, name, price = products[product_index]
            cost_ratio = 1.02 if name in {"Toned Milk 1 L", "Glucose Biscuits 300 g"} else rng.uniform(0.62, 0.82)
            discount = rng.choice([0, 0.05, 0.10, 0.15, 0.25, 0.35], p=[0.30, 0.22, 0.20, 0.16, 0.10, 0.02])
            if day.month in FESTIVE_MONTHS:
                discount += 0.05
            rows.append((
                f"DM{order_number:06d}", day.strftime("%Y-%m-%d"), region, city, store,
                f"C{customer:05d}", customer_type, category, name,
                int(rng.choice([1, 2, 3, 4, 5, 6], p=[0.36, 0.30, 0.17, 0.10, 0.05, 0.02])),
                price, round(float(discount), 2), round(price * cost_ratio, 2), payment,
            ))
    return pd.DataFrame(rows, columns=COLUMNS).sort_values(["order_date", "order_id"], ignore_index=True)


def add_dirty_rows(sales, rng):
    # Use disjoint rows so each issue has a clear count in the cleaning report.
    groups = rng.choice(len(sales), 360, replace=False).reshape(6, 60)
    dirty = sales.copy()
    dirty["unit_price"] = dirty["unit_price"].astype(object)
    blanks, spaces, case, quantity, price, dates = groups
    dirty.loc[blanks, "city"] = ""
    dirty.loc[spaces, "product_name"] = "  " + dirty.loc[spaces, "product_name"] + " "
    dirty.loc[case, "city"] = dirty.loc[case, "city"].str.swapcase()
    dirty.loc[quantity, "quantity"] *= -1
    dirty.loc[price[:30], "unit_price"] = "INR " + dirty.loc[price[:30], "unit_price"].astype(str)
    dirty.loc[price[30:], "unit_price"] = "price unavailable"
    dirty.loc[dates[::2], "order_date"] = pd.to_datetime(dirty.loc[dates[::2], "order_date"]).dt.strftime("%d/%m/%Y")
    dirty.loc[dates[1::2], "order_date"] = pd.to_datetime(dirty.loc[dates[1::2], "order_date"]).dt.strftime("%d-%b-%Y")
    candidates = sales.index.difference(groups.ravel())
    duplicates = rng.choice(candidates, 24, replace=False)
    return pd.concat([dirty, dirty.loc[duplicates]], ignore_index=True).sample(frac=1, random_state=42)


def export_airtable():
    rows = [
        {"record_type": "Product", "record_id": f"P{index:03d}", "name": name,
         "category": category, "unit_price": price}
        for index, (category, name, price) in enumerate(
            ((category, name, price) for category, items in CATALOG.items() for name, price in items), 1
        )
    ]
    rows.extend(
        {"record_type": "Store", "record_id": key, "name": f"DMart {city}", "city": city, "region": region}
        for key, (region, city) in STORES.items()
    )
    pd.DataFrame(rows).to_csv(DATA / "airtable_import.csv", index=False)


def main():
    DATA.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)
    raw = add_dirty_rows(make_orders(rng), rng)
    raw.to_csv(DATA / "dmart_sales_raw.csv", index=False)
    export_airtable()
    print(f"Wrote {len(raw):,} raw lines and the Airtable reference export.")


if __name__ == "__main__":
    main()
