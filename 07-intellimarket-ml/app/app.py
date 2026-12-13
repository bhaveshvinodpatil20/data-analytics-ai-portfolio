from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
from predict import load, risk
import ai_insights as ai

st.set_page_config(page_title="IntelliMarket AI", layout="wide")
metrics, models = st.cache_resource(load)(BASE / "models")
price, churn, groups = [metrics[k] for k in ("price", "churn", "segments")]
reg = price["comparison"][price["winner"]]
clf = churn["comparison"][churn["winner"]]
st.caption("SMART RETAIL    /    DECISION LAB                                      07")
st.title("IntelliMarket AI")
badge = st.empty()
mode = st.session_state.get("mode", "Gemini" if ai.key() else "Offline mode")
badge.badge("AI insights: " + mode)


def show(result):
    body, mode = result
    st.session_state.mode = mode
    badge.badge("AI insights: " + mode)
    st.markdown(body)


home, pricing, retention, segments, results, report = st.tabs(
    ["Home", "Price Predictor", "Churn Predictor", "Customer Segments", "Model Performance", "AI Business Report"])
with home:
    st.subheader("Where should the retail team focus?")
    st.write("Check a catalog price, prioritize retention calls and plan campaigns using simulated Indian retail orders.")
    a, b, c = st.columns(3)
    a.metric("Mean absolute price error", f"₹{reg['MAE']:,.0f}")
    b.metric("Churn recall", f"{clf['recall']:.1%}")
    c.metric("Behaviour groups", groups["k"])
    st.image(str(BASE / "architecture.png"))
    st.table(
        pd.DataFrame(
            {
                "Task": [
                    "MRP",
                    "120-day churn",
                    "Segments"],
                "Model": [
                    price["winner"],
                    churn["winner"],
                    "KMeans"],
                "Score": [
                    f"R² {reg['R2']:.3f}",
                    f"ROC-AUC {clf['ROC_AUC']:.3f}",
                    f"Silhouette {max(groups['scores']):.3f}"]}))
with pricing:
    catalog = pd.read_csv(BASE / "catalog.csv")
    sub = st.selectbox("Product type", catalog.sub_category.unique())
    row = catalog[catalog.sub_category == sub].iloc[[0]].copy().reset_index(drop=True)
    with st.form("quote"):
        cols = st.columns(3)
        row["brand_tier"] = cols[0].selectbox("Brand tier", catalog.brand_tier.unique())
        for i, col in enumerate(row.columns[3:]):
            row[col] = cols[(i + 1) % 3].number_input(col.replace("_",
                                                                  " ").title(),
                                                      value=float(row.at[0,
                                                                         col]),
                                                      min_value=float(catalog[col].min()),
                                                      max_value=float(catalog[col].max()))
        if st.form_submit_button("Estimate MRP"):
            amount = max(0, models["price"].predict(row)[0])
            st.metric("Estimated MRP", f"₹{amount:,.0f}")
            st.write(
                f"Approximate 90% prediction range ₹{max(0,amount-price['radius']):,.0f} – ₹{amount+price['radius']:,.0f}. Based on pooled validation errors across categories.")
            st.caption("Top factors across the catalog · " +
                       ", ".join(list(price["permutation"])[:3]))
with retention:
    data = pd.read_csv(BASE / "customers.csv", index_col=0)
    customer = st.selectbox("Customer on 1 September 2025", data.index)
    row = data.loc[[customer]]
    p, changes = risk(models["churn"], row, data)
    a, b = st.columns(2)
    a.plotly_chart(
        go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=p * 100,
                number={
                    "suffix": "%"},
                gauge={
                    "axis": {
                        "range": [
                            0,
                            100]},
                    "threshold": {
                        "value": 100 * clf["threshold"],
                        "line": {
                            "color": "orange",
                            "width": 4}}})).update_layout(
            height=250,
            margin=dict(
                t=40,
                b=20)),
        use_container_width=True)
    with b:
        st.subheader("High risk" if p >= clf["threshold"] else "Below outreach threshold")
        st.write(f"No order within 120 days · outreach starts at {clf['threshold']:.0%}")
        if st.button("Explain risk"):
            show(ai.explain_prediction(p, changes))
    st.dataframe(row)
with segments:
    profiles = groups["profiles"]
    points = pd.read_csv(BASE / "pca.csv")
    points["Group"] = points.cluster.map(lambda i: profiles[i]["name"])
    st.plotly_chart(
        px.scatter(
            points,
            x="PC1",
            y="PC2",
            color="Group",
            opacity=.55,
            template="plotly_white"),
        use_container_width=True)
    st.dataframe(pd.DataFrame(profiles).set_index("name"))
    if st.button("Plan campaigns"):
        show(ai.segment_strategy(profiles))
with results:
    for task, stats in [("price", price), ("churn", churn)]:
        st.subheader(stats["winner"])
        st.dataframe(pd.DataFrame(stats["comparison"]).T)
        for suffix in ["", "_drivers"]:
            st.image(str(BASE / (task + suffix + ".png")))
    st.caption("Clustering comparison on 600 customers")
    st.table(pd.DataFrame(groups["comparison"]).T)
with report:
    st.subheader("Executive briefing")
    st.caption("Only aggregate scores are used in this report.")
    if st.button("Create report", type="primary"):
        show(ai.model_report_summary(metrics))
