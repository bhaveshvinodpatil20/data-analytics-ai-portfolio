from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import inr_short

PROJECT = Path(__file__).resolve().parents[2] / "06-smart-retail-eda"
sys.path.insert(0, str(PROJECT / "src"))

from eda_utils import (NUMERIC_COLUMNS, TESTS, insights, iqr_outliers, kpis, load_and_merge,
                       run_test, test_conclusion, zscore_outliers)

TEAL = "#007E80"
INK = "#233958"
AMBER = "#D48630"
MEASURES = {
    "Selling price (₹)": "selling_price", "Units per line": "quantity", "Discount (%)": "discount_pct",
    "Delivery days": "delivery_days", "Customer rating": "customer_rating", "Net revenue (₹)": "revenue",
    "Profit (₹)": "profit", "Margin": "margin",
}


@st.cache_data
def load_retail():
    return load_and_merge()


def show_overview(frame):
    cards = kpis(frame)
    for column, (label, value) in zip(st.columns(5), cards.items()):
        column.metric(label, f"{value:.1%}" if label.endswith("rate") else inr_short(value))
    st.caption("AOV uses matching line revenue divided by distinct orders. A category filter can include part of a basket. "
               "Return rate uses lines and repeat rate uses customers in the selection.")
    revenue = frame.groupby(["category", "channel"], as_index=False)["revenue"].sum()
    st.plotly_chart(px.bar(revenue, x="category", y="revenue", color="channel", barmode="group",
                           title="Net revenue by category and channel",
                           labels={"category": "Category", "revenue": "Net revenue (₹)", "channel": "Channel"},
                           color_discrete_sequence=[INK, TEAL, AMBER]))


def show_distributions(frame):
    label = st.selectbox("Measure", list(MEASURES))
    values = frame[MEASURES[label]].dropna().astype(float)
    if values.empty:
        st.info("The selection has no observed values for this measure.")
        return
    left, right = st.columns(2)
    left.metric("IQR flags", f"{iqr_outliers(values).sum():,}")
    right.metric("Z-score flags", f"{zscore_outliers(values).sum():,}")
    left.plotly_chart(px.histogram(x=values, nbins=40, labels={"x": label},
                                  color_discrete_sequence=[TEAL], title="Distribution"))
    right.plotly_chart(px.box(x=values, labels={"x": label}, color_discrete_sequence=[INK], title="Boxplot"))
    st.caption("IQR flags points outside the 1.5 × IQR fences. Z-score flags values more than three standard deviations "
               "from the mean. Plausible bulk quantities and premium items remain in the analysis.")


def show_trends(frame, start, end):
    months = pd.period_range(start, end, freq="M").to_timestamp()
    monthly = frame.groupby("month")["revenue"].sum().reindex(months, fill_value=0).rename_axis("Month")
    st.plotly_chart(px.line(monthly.rename("Net revenue (₹)").reset_index(), x="Month", y="Net revenue (₹)",
                             markers=True, color_discrete_sequence=[TEAL], title="Monthly net revenue"))
    totals = monthly.copy()
    totals.index = pd.MultiIndex.from_arrays([monthly.index.year, monthly.index.month], names=["Year", "Month"])
    seasonality = totals.unstack().reindex(columns=range(1, 13))
    seasonality.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seasonality.index = seasonality.index.astype(str)
    st.plotly_chart(px.imshow(seasonality, color_continuous_scale="Teal", aspect="auto",
                              title="Seasonality by year and calendar month",
                              labels={"color": "Net revenue (₹)"}))


def show_correlations(frame):
    method = st.radio("Correlation method", ["Pearson", "Spearman"], horizontal=True).lower()
    values = frame[NUMERIC_COLUMNS].corr(method=method, min_periods=3)
    labels = {**dict(zip(MEASURES.values(), MEASURES)), "returned": "Returned"}
    values = values.rename(index=labels, columns=labels)
    st.plotly_chart(px.imshow(values, zmin=-1, zmax=1, color_continuous_midpoint=0,
                              color_continuous_scale="RdBu_r", text_auto=".2f", aspect="auto",
                              title=f"{method.title()} correlation", labels={"color": "Coefficient"}))
    st.caption("Pearson compares linear relationships. Spearman compares ranks. "
               "Blank cells have too few observations or a constant measure. Correlation alone cannot establish cause.")


def show_tests(frame):
    name = st.selectbox("Statistical test", list(TESTS))
    null, alternative = TESTS[name]
    st.write(f"**H₀** · {null}")
    st.write(f"**H₁** · {alternative}")
    st.caption("One observation per customer, using the earliest eligible order or rated line in the current selection. "
               "Results use an exploratory 5% threshold.")
    if st.button("Run test", type="primary"):
        try:
            statistic, p_value, sample = run_test(frame, name)
        except ValueError as error:
            st.info(str(error))
        else:
            first, second, third = st.columns(3)
            first.metric("p-value", f"{p_value:.3g}")
            second.metric("Test statistic", f"{statistic:.3f}")
            third.metric("Customers", f"{sample:,}")
            st.write(test_conclusion(p_value, name))


st.set_page_config(page_title="Smart Retail", layout="wide")
st.title("Smart Retail — Sales Insights & Analytics")
st.caption("Simulated Indian omnichannel retailer · Electronics, Fashion and Home · 2023–2025")
data = load_retail()
first_date, last_date = data["order_date"].min().date(), data["order_date"].max().date()
left, second, third, right = st.columns(4)
dates = left.date_input("Order dates", (first_date, last_date), min_value=first_date, max_value=last_date)
categories = sorted(data["category"].unique())
channels = sorted(data["channel"].unique())
tiers = sorted(data["city_tier"].unique())
category = second.multiselect("Category", categories, default=categories)
channel = third.multiselect("Channel", channels, default=channels)
tier = right.multiselect("City tier", tiers, default=tiers)
if len(dates) != 2:
    st.info("Choose a start and end date.")
    st.stop()
start, end = map(pd.Timestamp, dates)
frame = data[data["order_date"].between(start, end) & data["category"].isin(category)
             & data["channel"].isin(channel) & data["city_tier"].isin(tier)]
if frame.empty:
    st.info("No order lines match. Widen the date range or add filter values.")
    st.stop()

overview, distributions, trends, correlations, statistics, auto = st.tabs([
    "Overview KPIs", "Distributions & Outliers", "Trends", "Correlations", "Statistical Tests", "Auto Insights"
])
with overview:
    show_overview(frame)
with distributions:
    show_distributions(frame)
with trends:
    show_trends(frame, start, end)
with correlations:
    show_correlations(frame)
with statistics:
    show_tests(frame)
with auto:
    for sentence in insights(frame):
        st.markdown(f"- {sentence}")
