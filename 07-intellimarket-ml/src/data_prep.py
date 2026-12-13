from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "06-smart-retail-eda/data"
MODELS = ROOT / "models"
IMAGES = ROOT / "images"
MODELS.mkdir(exist_ok=True)
CUTOFF = pd.Timestamp("2025-09-01")
PRICE = [
    "category",
    "sub_category",
    "brand_tier",
    "warranty_months",
    "rating",
    "rating_count",
    "weight_kg",
    "launch_year"]


def products():
    return pd.read_csv(DATA / "products.csv")[PRICE + ["mrp"]]


def snapshot(cutoff=CUTOFF):
    d = pd.read_parquet(DATA / "smart_retail_clean.parquet")
    end = cutoff + pd.Timedelta(days=120)
    if d.order_date.max() < end - pd.Timedelta(days=1):
        raise ValueError("Incomplete follow-up")
    past = d[d.order_date < cutoff].copy()
    future = d[(d.order_date >= cutoff) & (d.order_date < end)]
    # Only count outcomes observable at the snapshot.
    delivered = past.order_date + pd.to_timedelta(past.delivery_days, unit="D")
    past["returned"] = past.return_recorded_date.lt(cutoff).astype(int)
    past.loc[delivered >= cutoff, ["delivery_days", "customer_rating"]] = float("nan")
    past["app"] = past.channel.eq("App")
    past["online"] = past.channel.eq("Online")
    orders = past.groupby(
        [
            "customer_id", "order_id"], as_index=False).agg(
        date=(
            "order_date", "min"), sales=(
            "gross_sales", "sum"), returns=(
            "returned", "max"), delivery=(
            "delivery_days", "mean"), rating=(
            "customer_rating", "mean"), discount=(
            "discount_pct", "mean"), app=(
            "app", "mean"), online=(
            "online", "mean")).sort_values("date")
    orders["gap"] = orders.groupby("customer_id").date.diff().dt.days
    g = orders.groupby("customer_id")
    x = g.agg(
        last=(
            "date", "max"), frequency=(
            "date", "size"), monetary=(
                "sales", "sum"), avg_order=(
                    "sales", "mean"), return_rate=(
                        "returns", "mean"), avg_delivery=(
                            "delivery", "mean"), avg_rating=(
                                "rating", "mean"), discount_affinity=(
                                    "discount", "mean"), app_share=(
                                        "app", "mean"), online_share=(
                                            "online", "mean"))
    x["gap_trend"] = g.gap.last() - g.gap.mean()
    dates = x.pop("last")
    x["recency"] = (cutoff - dates).dt.days
    customers = pd.read_csv(
        DATA / "customers.csv",
        index_col="customer_id",
        parse_dates=["signup_date"])
    x = x.join(customers[["membership", "city_tier"]])
    x["tenure"] = (cutoff - customers.signup_date).dt.days
    y = pd.Series((~x.index.isin(future.customer_id)).astype(int), index=x.index, name="churn")
    return x, y, dates
