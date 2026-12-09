from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REGIONS = {
    "North": ("Delhi", "Jaipur", "Lucknow"),
    "South": ("Bengaluru", "Hyderabad", "Chennai"),
    "East": ("Kolkata", "Bhubaneswar"),
    "West": ("Mumbai", "Pune", "Ahmedabad"),
    "Central": ("Indore", "Bhopal"),
}
STORES = {
    f"ST{index:02d}": (region, city)
    for index, (region, city) in enumerate(
        ((region, city) for region, cities in REGIONS.items() for city in cities), 1
    )
}
CATALOG = {
    "Grocery": [("Toor Dal 1 kg", 149), ("Poha 500 g", 54), ("Cooking Oil 1 L", 142)],
    "Staples": [("Basmati Rice 5 kg", 479), ("Wheat Atta 5 kg", 239), ("Sugar 1 kg", 49)],
    "Personal Care": [("Shampoo 340 ml", 219), ("Bath Soap 4 Pack", 124), ("Toothpaste 150 g", 89)],
    "Home Care": [("Detergent 2 kg", 249), ("Floor Cleaner 1 L", 159), ("Dishwash Gel 500 ml", 105)],
    "Beverages": [("Assam Tea 500 g", 245), ("Mango Drink 1 L", 88), ("Instant Coffee 100 g", 279)],
    "Snacks": [("Masala Namkeen 400 g", 109), ("Glucose Biscuits 300 g", 42), ("Potato Chips 90 g", 35)],
    "Dairy": [("Toned Milk 1 L", 61), ("Paneer 200 g", 99), ("Curd 400 g", 53)],
    "Apparel": [("Cotton T-Shirt", 329), ("Kids Shorts", 259), ("Cotton Socks 3 Pack", 139)],
}
PRICES = {name: price for products in CATALOG.values() for name, price in products}
CUSTOMER_TYPES = ("New", "Returning", "Member")
PAYMENT_MODES = ("UPI", "Card", "Cash", "Wallet")
COLUMNS = (
    "order_id", "order_date", "region", "city", "store_id", "customer_id",
    "customer_type", "category", "product_name", "quantity", "unit_price",
    "discount_pct", "unit_cost", "payment_mode",
)
FESTIVE_MONTHS = (3, 10, 11)


def project_details():
    return {
        "title": "DMart Retail Sales Analytics Dashboard",
        "problem": "Which regions and categories drive sales, and where do discounts erode margin?",
        "tools": "Excel, Python, Streamlit",
        "status": "Available locally",
    }


def load_sales():
    sales = pd.read_csv(DATA / "dmart_sales_clean.csv", parse_dates=["order_date"])
    sales["revenue"] = sales["quantity"] * sales["unit_price"] * (1 - sales["discount_pct"])
    sales["cost"] = sales["quantity"] * sales["unit_cost"]
    sales["profit"] = sales["revenue"] - sales["cost"]
    return sales


def metrics(sales):
    revenue = sales["revenue"].sum()
    profit = sales["profit"].sum()
    orders = sales["order_id"].nunique()
    return {
        "revenue": revenue,
        "profit": profit,
        "margin": profit / revenue if revenue else None,
        "orders": orders,
        "aov": revenue / orders if orders else None,
    }


def festive_uplift(sales, start, end):
    # Include zero-sales days so filters do not inflate the daily baseline.
    calendar = pd.date_range(start, end)
    daily = sales.groupby("order_date")["revenue"].sum().reindex(calendar, fill_value=0)
    festive = daily.index.month.isin(FESTIVE_MONTHS)
    normal_mean = daily[~festive].mean()
    if festive.any() and (~festive).any() and normal_mean > 0:
        return daily[festive].mean() / normal_mean - 1
    return None
