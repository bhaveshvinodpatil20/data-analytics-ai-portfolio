from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import footer, page_header

DATA = Path(__file__).resolve().parents[2] / "05-swarnascope-tableau" / "data" / "clean"
TABLEAU = ("https://public.tableau.com/app/profile/raj.patil8469/viz/"
           "SwarnaScope_Jewellery_Analytics/GoldPriceandInventory")
GOLD = "#B8860B"
MAROON = "#7B1E3A"
AGE_ORDER = ["0-90 days", "91-180 days", "181-365 days", "Over 1 year"]
AGE_COLORS = ["#2E6F95", "#E0A030", "#C8553D", MAROON]


@st.cache_data
def load():
    sales = pd.read_csv(DATA / "sales_clean.csv", parse_dates=["invoice_date", "month"])
    stock = pd.read_csv(DATA / "inventory.csv")
    stock["ageing"] = pd.cut(stock["days_in_stock"], [-1, 90, 180, 365, 10_000], labels=AGE_ORDER)
    return sales, stock


def chart(fig):
    fig.update_layout(margin=dict(l=5, r=10, t=40, b=5))
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


st.set_page_config(page_title="SwarnaScope", layout="wide")
page_header("SwarnaScope", "Jewellery retail sales and inventory analytics for a four-store chain in Jalgaon district.")
st.caption("Simulated data, January 2024 to December 2025. The chain is fictional and metal rates are illustrative. "
           f"[Open the Tableau Public dashboards]({TABLEAU})")

sales, stock = load()
with st.sidebar:
    st.header("Filters")
    years = st.multiselect("Year", sorted(sales["year"].unique()), default=sorted(sales["year"].unique()))
    stores = st.multiselect("Store", sorted(sales["store_name"].unique()), default=sorted(sales["store_name"].unique()))
    metals = st.multiselect("Metal", sorted(sales["metal_group"].unique()), default=sorted(sales["metal_group"].unique()))
view = sales[sales["year"].isin(years) & sales["store_name"].isin(stores) & sales["metal_group"].isin(metals)]
if view.empty:
    st.info("No invoice lines match these filters.")
    st.stop()

net, profit, invoices = view["taxable_value"].sum(), view["gross_profit"].sum(), view["invoice_id"].nunique()
cards = st.columns(5)
cards[0].metric("Net sales", f"₹{net / 1e7:,.1f} Cr", border=True)
cards[1].metric("Gross profit", f"₹{profit / 1e7:,.1f} Cr", border=True)
cards[2].metric("Margin", f"{profit / net:.2%}", border=True)
cards[3].metric("Invoices", f"{invoices:,}", border=True)
cards[4].metric("Avg ticket", f"₹{net / invoices / 1e5:,.2f} L", border=True)

overview, gold, inventory = st.tabs(["Sales overview", "Gold price and demand", "Inventory health"])

with overview:
    monthly = view.groupby("month", as_index=False)["taxable_value"].sum()
    monthly["Net sales (₹ Cr)"] = monthly["taxable_value"] / 1e7
    chart(px.line(monthly, x="month", y="Net sales (₹ Cr)", markers=True, title="Monthly net sales",
                  labels={"month": "Month"}, color_discrete_sequence=[GOLD]))
    a, b = st.columns(2)
    category = view.groupby("category").agg(sales=("taxable_value", "sum"), profit=("gross_profit", "sum"))
    category["Net sales (₹ Cr)"] = category["sales"] / 1e7
    category["Margin %"] = category["profit"] / category["sales"] * 100
    category = category.sort_values("Net sales (₹ Cr)").reset_index()
    with a:
        chart(px.bar(category, x="Net sales (₹ Cr)", y="category", color="Margin %", orientation="h",
                     title="Sales by category, coloured by margin", labels={"category": ""},
                     color_continuous_scale=["#F3E3B5", GOLD, MAROON]))
    occasion = view.groupby("occasion", as_index=False)["taxable_value"].sum()
    with b:
        chart(px.pie(occasion, names="occasion", values="taxable_value", hole=0.5, title="Share of sales by occasion",
                     color_discrete_sequence=[MAROON, GOLD, "#2E6F95", "#8A8A8A", "#C8553D"]))

with gold:
    daily = view.groupby("invoice_date")["taxable_value"].sum()
    regular = daily[~daily.index.isin(view.loc[view["festival"].notna(), "invoice_date"])].mean()
    festival = (view[view["festival"].notna()]
                .assign(day=lambda f: f["festival"] + " " + f["invoice_date"].dt.year.astype(str))
                .groupby("day")["taxable_value"].sum().div(1e5).sort_values().rename("Sales (₹ L)").reset_index())
    a, b = st.columns(2)
    with a:
        fig = px.bar(festival, x="Sales (₹ L)", y="day", orientation="h", labels={"day": ""},
                     title="Festival-day sales against an average regular day", color_discrete_sequence=[GOLD])
        fig.add_vline(x=regular / 1e5, line_dash="dash", line_color=MAROON,
                      annotation_text=f"Regular day ₹{regular / 1e5:,.1f} L")
        chart(fig)
    gold22 = view[view["metal"] == "Gold 22K"]
    quarter = (gold22.assign(quarter=gold22["invoice_date"].dt.to_period("Q").astype(str))
               .groupby("quarter").agg(rate=("rate_per_g", "mean"), weight=("weight_g", "mean")).reset_index())
    with b:
        fig = px.scatter(quarter, x="rate", y="weight", text="quarter", title="Lighter pieces as the 22K rate rises",
                         labels={"rate": "Average 22K rate (₹ per gram)", "weight": "Average 22K piece (g)"},
                         color_discrete_sequence=[MAROON])
        fig.update_traces(textposition="top center")
        chart(fig)
    pay = view.groupby("payment_mode", as_index=False)["taxable_value"].sum().sort_values("taxable_value")
    pay["Share %"] = pay["taxable_value"] / pay["taxable_value"].sum() * 100
    chart(px.bar(pay, x="Share %", y="payment_mode", orientation="h", title="Payment mode share of sales",
                 labels={"payment_mode": ""}, color_discrete_sequence=[GOLD]))

with inventory:
    shown = stock[stock["store_name"].isin(stores)]
    aged = shown.loc[shown["days_in_stock"] > 365, "value_at_snapshot"].sum()
    st.metric("Stock unsold for over a year", f"₹{aged / 1e7:,.2f} Cr",
              f"{aged / shown['value_at_snapshot'].sum():.1%} of stock value", delta_color="off", border=True)
    ageing = shown.groupby(["category", "ageing"], observed=True, as_index=False)["value_at_snapshot"].sum()
    ageing["Stock value (₹ Cr)"] = ageing["value_at_snapshot"] / 1e7
    chart(px.bar(ageing, x="Stock value (₹ Cr)", y="category", color="ageing", orientation="h",
                 category_orders={"ageing": AGE_ORDER}, color_discrete_sequence=AGE_COLORS,
                 title="Stock value by category and days in stock (31 Dec 2025)",
                 labels={"category": "", "ageing": "Days in stock"}))
    st.caption("Store filter applies to stock. Year and metal filters apply to sales only, because stock is a single snapshot.")

footer()
