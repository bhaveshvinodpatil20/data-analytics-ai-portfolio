"""Shared data prep and analysis for the notebook and Streamlit hub."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path(__file__).resolve().parents[1] / "data"
FESTIVE_MONTHS = (10, 11)
NUMERIC_COLUMNS = ["selling_price", "quantity", "discount_pct", "delivery_days",
                   "customer_rating", "returned", "revenue", "profit", "margin"]
TESTS = {
    "Welch t-test": ("Mean order value is equal in Online and Store.",
                     "Mean order value differs between Online and Store."),
    "Chi-square": ("Sales channel and order return status are independent.",
                   "Sales channel and order return status are associated."),
    "One-way ANOVA": ("Mean customer rating is equal across product categories.",
                      "At least one category has a different mean rating."),
}


def clean(frame, table):
    frame = frame.drop_duplicates().copy()
    keys = {"customers": ["customer_id"], "products": ["product_id"], "orders": ["order_id", "product_id"]}
    if frame.duplicated(keys[table]).any() or frame[keys[table]].isna().any().any():
        raise ValueError(f"{table} contains conflicting or missing keys.")
    if table == "customers":
        frame["signup_date"] = pd.to_datetime(frame["signup_date"])
        frame["age"] = frame["age"].astype("Int64")
        frame["acquisition_channel"] = frame["acquisition_channel"].fillna("Unknown")
    elif table == "products":
        for column in ("rating", "weight_kg"):
            frame[f"{column}_missing"] = frame[column].isna()
            family_median = frame.groupby("sub_category")[column].transform("median")
            frame[column] = frame[column].fillna(family_median).fillna(frame[column].median())
    else:
        frame["order_date"] = pd.to_datetime(frame["order_date"])
        frame["return_recorded_date"] = pd.to_datetime(frame["return_recorded_date"])
        frame["delivery_days"] = frame["delivery_days"].astype("Int64")
        frame["customer_rating"] = frame["customer_rating"].astype("Int64")
        frame["returned"] = frame["returned"].astype("int8")
        frame["payment_mode"] = frame["payment_mode"].fillna("Unknown")
        frame["return_reason"] = frame["return_reason"].fillna(
            frame["returned"].map({0: "Not returned", 1: "Unknown"})
        )
    return frame


def add_features(frame):
    frame = frame.copy()
    frame["gross_sales"] = (frame["quantity"] * frame["selling_price"]).round(2)
    kept = frame["returned"].eq(0)
    frame["revenue"] = frame["gross_sales"].where(kept, 0)
    frame["profit"] = (frame["revenue"] - (frame["quantity"] * frame["cost"]).where(kept, 0)).round(2)
    frame["margin"] = frame["profit"].div(frame["revenue"].where(frame["revenue"] > 0))
    frame["month"] = frame["order_date"].dt.to_period("M").dt.to_timestamp()
    frame["weekday"] = frame["order_date"].dt.day_name()
    frame["festive_flag"] = frame["order_date"].dt.month.isin(FESTIVE_MONTHS)
    frame["age_group"] = (pd.cut(frame["age"].astype(float), [17, 24, 34, 44, 54, 120],
                                labels=["18–24", "25–34", "35–44", "45–54", "55+"])
                          .cat.add_categories("Unknown").fillna("Unknown"))
    return frame


def load_and_merge(data_dir=DATA):
    customers, products, orders = (clean(pd.read_csv(data_dir / f"{name}.csv"), name)
                                   for name in ("customers", "products", "orders"))
    merged = orders.merge(customers, on="customer_id", how="left", validate="many_to_one", indicator=True)
    if merged["_merge"].ne("both").any():
        raise ValueError("An order has no matching customer.")
    merged = merged.drop(columns="_merge").merge(products, on="product_id", how="left",
                                                 validate="many_to_one", indicator=True)
    if merged["_merge"].ne("both").any() or merged["order_date"].lt(merged["signup_date"]).any():
        raise ValueError("An order has no matching product or predates signup.")
    return add_features(merged.drop(columns="_merge")).sort_values(["order_date", "order_id", "product_id"],
                                                                  ignore_index=True)


def iqr_outliers(values):
    q1, q3 = values.quantile([0.25, 0.75])
    spread = q3 - q1
    return (values.lt(q1 - 1.5 * spread) | values.gt(q3 + 1.5 * spread)).fillna(False)


def zscore_outliers(values):
    spread = values.std(ddof=0)
    if pd.isna(spread) or spread == 0:
        return pd.Series(False, index=values.index)
    return ((values - values.mean()).abs().div(spread) > 3).fillna(False)


def order_summary(frame):
    return (frame.groupby(["order_id", "customer_id", "order_date", "channel"], as_index=False)
            .agg(order_value=("revenue", "sum"), returned=("returned", "max")))


def kpis(frame):
    order_counts = frame.groupby("customer_id")["order_id"].nunique()
    orders = frame["order_id"].nunique()
    revenue = frame["revenue"].sum()
    return {"Revenue": revenue, "Profit": frame["profit"].sum(),
            "AOV": revenue / orders if orders else np.nan, "Return rate": frame["returned"].mean(),
            "Repeat rate": order_counts.gt(1).mean()}


def run_test(frame, name):
    # One observation per customer avoids counting repeat shoppers as independent observations.
    if name == "One-way ANOVA":
        sample = (frame.dropna(subset=["customer_rating"]).sort_values(["order_date", "order_id", "product_id"])
                  .drop_duplicates("customer_id"))
        groups = [sample.loc[sample["category"].eq(category), "customer_rating"].to_numpy(dtype=float)
                  for category in sorted(frame["category"].unique())]
        if len(groups) < 2 or any(len(group) < 2 or np.ptp(group) == 0 for group in groups):
            raise ValueError("ANOVA needs at least two categories with varying ratings and two customers each.")
        result = stats.f_oneway(*groups, equal_var=False)
    else:
        orders = order_summary(frame).sort_values(["order_date", "order_id"])
        if name == "Welch t-test":
            orders = orders[orders["channel"].isin(["Online", "Store"])]
        sample = orders.drop_duplicates("customer_id")
        if name == "Welch t-test":
            groups = [sample.loc[sample["channel"].eq(channel), "order_value"].to_numpy()
                      for channel in ("Online", "Store")]
            if any(len(group) < 2 or np.ptp(group) == 0 for group in groups):
                raise ValueError("Select Online and Store with at least two customers and varying order values each.")
            result = stats.ttest_ind(*groups, equal_var=False)
        elif name == "Chi-square":
            counts = pd.crosstab(sample["channel"], sample["returned"])
            if min(counts.shape) < 2:
                raise ValueError("Select at least two channels with returned and non-returned orders in the sample.")
            result = stats.chi2_contingency(counts)
            if result.expected_freq.min() < 5:
                raise ValueError("Widen the filters until every expected count is at least five.")
        else:
            raise ValueError(f"Unknown test: {name}")
    return float(result.statistic), float(result.pvalue), len(sample)


def test_conclusion(p_value, name):
    if p_value < 0.05:
        return {"Welch t-test": "Reject H₀. Mean basket value differs between Online and Store.",
                "Chi-square": "Reject H₀. Sales channel and order returns are associated.",
                "One-way ANOVA": "Reject H₀. Mean customer rating differs for at least one category."}[name]
    return "Fail to reject H₀. The sample provides insufficient evidence for the alternative at the 5% level."


def rfm(frame, cutoff):
    history = frame.loc[frame["order_date"].lt(cutoff)]
    known_revenue = history["gross_sales"].mask(history["return_recorded_date"].lt(pd.Timestamp(cutoff)), 0)
    summary = history.assign(known_revenue=known_revenue).groupby("customer_id").agg(
        last_order=("order_date", "max"), frequency=("order_id", "nunique"), monetary=("known_revenue", "sum"))
    summary["recency_days"] = (pd.Timestamp(cutoff) - summary.pop("last_order")).dt.days
    return summary[["recency_days", "frequency", "monetary"]]


def churn_snapshot(frame, cutoff, horizon_days=90):
    """Summarize 180 days of activity and label absence of a purchase in the next 90 days."""
    cutoff = pd.Timestamp(cutoff)
    horizon = cutoff + pd.Timedelta(days=horizon_days)
    if (horizon_days < 1 or horizon > frame["order_date"].max() + pd.Timedelta(days=1)
            or cutoff - pd.Timedelta(days=180) < frame["order_date"].min()):
        raise ValueError("The dataset must cover the full lookback and outcome windows.")
    prior = frame[frame["order_date"].between(cutoff - pd.Timedelta(days=180), cutoff, inclusive="left")]
    recent = prior["order_date"].ge(cutoff - pd.Timedelta(days=90))
    recent_orders = prior[recent].groupby("customer_id")["order_id"].nunique()
    previous_orders = prior[~recent].groupby("customer_id")["order_id"].nunique()
    result = rfm(prior, cutoff)
    result["orders_last_90d"] = recent_orders.reindex(result.index, fill_value=0)
    result["orders_prev_90d"] = previous_orders.reindex(result.index, fill_value=0)
    result["order_count_change"] = result["orders_last_90d"] - result["orders_prev_90d"]
    delivered_date = prior["order_date"] + pd.to_timedelta(prior["delivery_days"].astype(float), unit="D")
    delivered = prior[delivered_date.lt(cutoff)]
    # Returns are recorded within 12 days of delivery in this simulation.
    mature = prior[delivered_date.lt(cutoff - pd.Timedelta(days=12))]
    result["return_rate"] = mature.groupby("customer_id")["returned"].mean()
    result["mean_delivery_days"] = delivered.groupby("customer_id")["delivery_days"].mean()
    future_customers = frame.loc[frame["order_date"].between(cutoff, horizon, inclusive="left"), "customer_id"]
    result["churned"] = (~result.index.isin(future_customers)).astype("int8")
    return result


def cohort_retention(frame):
    activity = frame[["customer_id", "month"]].drop_duplicates().copy()
    activity["cohort"] = activity.groupby("customer_id")["month"].transform("min")
    activity["age"] = ((activity["month"].dt.year - activity["cohort"].dt.year) * 12 +
                       activity["month"].dt.month - activity["cohort"].dt.month)
    counts = pd.crosstab(activity["cohort"], activity["age"]).sort_index()
    retention = counts.div(counts[0], axis=0)
    last = activity["month"].max().to_period("M")
    for cohort in retention.index:
        max_age = (last - cohort.to_period("M")).n
        retention.loc[cohort, retention.columns > max_age] = np.nan
    retention.index = retention.index.strftime("%Y-%m")
    return retention


def insights(frame):
    cards = kpis(frame)
    category = frame.groupby("category")["revenue"].sum().sort_values(ascending=False)
    channel = frame.groupby("channel")["revenue"].sum().sort_values(ascending=False)
    tier = frame.groupby("city_tier")["revenue"].sum().sort_values(ascending=False)
    avg_month = frame.groupby(["festive_flag", "month"])["revenue"].sum().groupby(level=0).mean()
    delays = frame.dropna(subset=["delivery_days"])
    fast, late = delays[delays["delivery_days"].between(1, 3)], delays[delays["delivery_days"].ge(7)]
    sentences = [
        f"{category.index[0]} led categories at ₹{category.iloc[0]:,.0f} in net revenue.",
        f"{channel.index[0]} led channels at ₹{channel.iloc[0]:,.0f}, and Tier {tier.index[0]} led city tiers "
        f"at ₹{tier.iloc[0]:,.0f}.",
        f"{cards['Repeat rate']:.1%} of purchasing customers placed at least two distinct orders.",
        f"{cards['Return rate']:.1%} of lines were returned across {frame['order_id'].nunique():,} orders.",
    ]
    if len(avg_month) == 2 and avg_month.loc[False] > 0:
        uplift = avg_month.loc[True] / avg_month.loc[False] - 1
        sentences.append(f"Average monthly revenue in October and November was {abs(uplift):.1%} "
                         f"{'higher' if uplift >= 0 else 'lower'} than in other months in this selection.")
    if not fast.empty and not late.empty:
        sentences.append(f"Returns were {late['returned'].mean():.1%} for delivery in 7+ days and "
                         f"{fast['returned'].mean():.1%} for delivery in 1–3 days.")
    return sentences
