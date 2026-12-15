import pandas as pd
import plotly.express as px
import streamlit as st

from utils import footer, inr_short, kpi_card, load_project_module, page_header


project = load_project_module("01-dmart-retail-excel")
details = project.project_details()
st.set_page_config(page_title=details["title"], layout="wide")
page_header(details["title"], details["problem"])
st.caption("Synthetic Indian supermarket data for 2024–2025. Amounts are in Indian rupees.")

LABELS = {
    "revenue": "Revenue (₹)", "profit": "Profit (₹)", "month": "Month",
    "region": "Region", "category": "Category", "product_name": "Product",
    "discount_pct": "Discount",
}
TEAL = ["#146C63"]


@st.cache_data
def load_sales(source_modified):
    # The timestamp changes when the cleaning script replaces the CSV.
    return project.load_sales()


def currency(value):
    return f"₹{value:,.2f}" if value is not None else "—"


def percent(value):
    return f"{value:.1%}" if value is not None else "—"


def plot(figure):
    figure.update_layout(margin=dict(l=15, r=15, t=55, b=20))
    st.plotly_chart(figure, use_container_width=True)


def show_insights(sales, start, end):
    regional = sales.groupby("region")["revenue"].sum()
    totals = sales.groupby("category")[["profit", "revenue"]].sum()
    margins = totals["profit"] / totals["revenue"]
    best, worst = regional.idxmax(), margins.idxmin()
    uplift = project.festive_uplift(sales, start, end)
    with st.container(border=True):
        st.subheader("Insights")
        st.write(f"**Highest-revenue region:** {best} at {currency(regional[best])}.")
        st.write(f"**Lowest-margin category:** {worst} at {percent(margins[worst])}.")
        if uplift is None:
            st.write("Festive uplift requires both festive and other dates and a positive non-festive baseline.")
        else:
            st.write(f"**Festive uplift:** {uplift:+.1%} in average daily revenue during March, October, and November compared with other months in this view.")


source = project.DATA / "dmart_sales_clean.csv"
if not source.exists():
    st.error("The clean sales CSV is missing. Run the data and cleaning scripts, then reload.")
    st.stop()

sales = load_sales(source.stat().st_mtime_ns)
first_day = sales["order_date"].min().date()
last_day = sales["order_date"].max().date()
with st.sidebar:
    st.subheader("Sales filters")
    days = st.date_input("Date range", (first_day, last_day), min_value=first_day, max_value=last_day)
    regions = st.multiselect("Region", list(project.REGIONS), placeholder="All regions")
    categories = st.multiselect("Category", list(project.CATALOG), placeholder="All categories")
    customer_types = st.multiselect("Customer type", list(project.CUSTOMER_TYPES), placeholder="All customer types")
    st.download_button(
        "Download clean CSV", source.read_bytes(), file_name=source.name, mime="text/csv",
        help="Downloads the complete clean dataset.",
    )

if len(days) != 2:
    st.info("Select both a start and end date.")
    st.stop()

start, end = map(pd.Timestamp, days)
visible = sales[sales["order_date"].between(start, end)]
for column, choices in [("region", regions), ("category", categories), ("customer_type", customer_types)]:
    if choices:
        visible = visible[visible[column].isin(choices)]

if visible.empty:
    st.info("No sales lines match the current filters.")
    footer()
    st.stop()

summary = project.metrics(visible)
for column, (label, value) in zip(st.columns(5), [
    ("Total Revenue", inr_short(summary["revenue"])),
    ("Profit", inr_short(summary["profit"])),
    ("Margin", percent(summary["margin"])),
    ("Orders", f'{summary["orders"]:,}'),
    ("AOV", currency(summary["aov"])),
]):
    with column:
        kpi_card(label, value)
st.caption(f"{len(visible):,} matching lines. AOV divides matching revenue by distinct matching orders.")

monthly = (
    visible.groupby(visible["order_date"].dt.to_period("M"))["revenue"].sum()
    .reindex(pd.period_range(start, end, freq="M"), fill_value=0)
    .rename_axis("month").reset_index()
)
monthly["month"] = monthly["month"].dt.to_timestamp()
plot(px.line(monthly, x="month", y="revenue", title="Monthly revenue", markers=True,
             labels=LABELS, color_discrete_sequence=TEAL))

left, right = st.columns(2)
with left:
    regional = visible.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    plot(px.bar(regional, x="region", y="revenue", title="Revenue by region",
                labels=LABELS, color_discrete_sequence=TEAL))
with right:
    category = visible.groupby("category", as_index=False)["revenue"].sum()
    plot(px.treemap(category, path=["category"], values="revenue", color="revenue",
                    color_continuous_scale="Teal", title="Revenue share by category", labels=LABELS))

top = visible.groupby("product_name", as_index=False)["revenue"].sum().nlargest(10, "revenue")
ranking = px.bar(top, x="revenue", y="product_name", title="Top 10 products by revenue",
                 labels=LABELS, color_discrete_sequence=TEAL)
ranking.update_yaxes(autorange="reversed")
plot(ranking)

scatter = px.scatter(visible, x="discount_pct", y="profit", color="category", opacity=0.42,
                     hover_name="product_name", labels=LABELS, title="Line profit vs discount")
scatter.update_xaxes(tickformat=".0%")
scatter.add_hline(y=0, line_dash="dot", line_color="#9C1626")
plot(scatter)

show_insights(visible, start, end)
footer()
