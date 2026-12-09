import pandas as pd

from project import CATALOG, COLUMNS, CUSTOMER_TYPES, DATA, PAYMENT_MODES, PRICES, STORES


def clean_sales(raw):
    sales = raw.copy()
    report = []

    def record(issue, count, action):
        report.append((issue, int(count), action))

    duplicate = sales.duplicated()
    record("Exact duplicate rows", duplicate.sum(), "Keep the first copy")
    sales = sales.loc[~duplicate].copy()

    trimmed = sales.apply(lambda column: column.str.strip())
    record("Extra spaces", sales.ne(trimmed).sum().sum(), "Trim leading and trailing whitespace")
    sales = trimmed
    cities = sales["store_id"].map({key: value[1] for key, value in STORES.items()})
    blank = sales["city"].eq("")
    record("Blank city", blank.sum(), "Restore city from the store master")
    sales.loc[blank, "city"] = cities[blank]
    mixed = sales["city"].ne(cities) & sales["city"].str.casefold().eq(cities.str.casefold())
    record("Mixed-case city", mixed.sum(), "Use the city spelling in the store master")
    sales.loc[mixed, "city"] = cities[mixed]

    quantity = pd.to_numeric(sales["quantity"], errors="raise")
    record("Negative quantity", quantity.lt(0).sum(), "Restore positive sales quantity")
    if (quantity % 1).ne(0).any():
        raise ValueError("Sales quantity must be a whole number.")
    sales["quantity"] = quantity.abs().astype(int)

    price = sales["unit_price"].str.removeprefix("INR ").str.strip()
    record("Currency text in price", sales["unit_price"].str.startswith("INR ").sum(), "Remove the INR prefix")
    numeric_price = pd.to_numeric(price, errors="coerce")
    missing_price = numeric_price.isna()
    record("Unreadable price", missing_price.sum(), "Restore the fixed list price from the product master")
    sales["unit_price"] = numeric_price.fillna(sales["product_name"].map(PRICES))

    date = sales["order_date"]
    iso = date.str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    parsed = pd.to_datetime(date.where(iso), format="%Y-%m-%d", errors="coerce")
    for date_format in ("%d/%m/%Y", "%d-%b-%Y"):
        parsed = parsed.fillna(pd.to_datetime(date.where(~iso), format=date_format, errors="coerce"))
    record("Non-ISO date", (~iso & parsed.notna()).sum(), "Parse day-first formats and write ISO dates")
    sales["order_date"] = parsed
    for column in ("discount_pct", "unit_cost"):
        sales[column] = pd.to_numeric(sales[column], errors="raise")

    duplicate = sales.duplicated()
    record("Duplicates after normalization", duplicate.sum(), "Keep the first normalized copy")
    sales = sales.loc[~duplicate].copy()
    return sales.sort_values(["order_date", "order_id", "product_name"]), report


def validate(sales):
    if sales.empty or sales.isna().any().any() or sales.eq("").any().any():
        raise ValueError("Clean data contains missing or unparseable values.")
    if sales.duplicated(["order_id", "product_name"]).any():
        raise ValueError("An order contains more than one line for the same product.")
    product_categories = {name: category for category, items in CATALOG.items() for name, _ in items}
    related = sales.groupby("order_id")[["order_date", "store_id", "customer_id", "payment_mode", "customer_type"]]
    checks = [
        sales["city"].eq(sales["store_id"].map({key: value[1] for key, value in STORES.items()})).all(),
        sales["region"].eq(sales["store_id"].map({key: value[0] for key, value in STORES.items()})).all(),
        sales["category"].eq(sales["product_name"].map(product_categories)).all(),
        sales["customer_type"].isin(CUSTOMER_TYPES).all(),
        sales["payment_mode"].isin(PAYMENT_MODES).all(),
        sales["order_date"].between("2024-01-01", "2025-12-31").all(),
        sales["discount_pct"].between(0, 1, inclusive="left").all(),
        sales[["quantity", "unit_price", "unit_cost"]].gt(0).all().all(),
        related.nunique().le(1).all().all(),
    ]
    if not all(checks):
        raise ValueError("Clean data violates the sales schema or order-level consistency.")


def main():
    raw = pd.read_csv(DATA / "dmart_sales_raw.csv", dtype=str, keep_default_na=False)
    if tuple(raw.columns) != COLUMNS:
        raise ValueError("Raw data columns differ from the expected sales schema.")
    sales, report = clean_sales(raw)
    validate(sales)
    log = pd.DataFrame(report, columns=["issue", "count", "action"])
    log.to_csv(DATA / "cleaning_log.csv", index=False)
    sales.to_csv(DATA / "dmart_sales_clean.csv", index=False, date_format="%Y-%m-%d")
    print(f"Cleaning report | {len(raw):,} raw lines | {len(sales):,} clean lines")
    print(log.to_string(index=False))


if __name__ == "__main__":
    main()
