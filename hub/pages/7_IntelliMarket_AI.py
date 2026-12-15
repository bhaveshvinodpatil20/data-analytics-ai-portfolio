import json
from pathlib import Path

import pandas as pd
import streamlit as st

from utils import footer, page_header

PROJECT = Path(__file__).resolve().parents[2] / "07-intellimarket-ml"
LIVE = "https://intellimarket-ml.streamlit.app/"


@st.cache_data
def load_metrics():
    return json.loads((PROJECT / "app" / "models" / "metrics.json").read_text(encoding="utf-8"))


def comparison(section, columns):
    table = pd.DataFrame(section["comparison"]).T[columns]
    return table.style.format("{:.3f}").highlight_max(axis=0, color="#D7F0E6")


st.set_page_config(page_title="IntelliMarket AI", layout="wide")
page_header("IntelliMarket AI", "Customer churn, customer segments and MRP prediction for an Indian retailer.")
st.link_button("Open the live IntelliMarket app", LIVE)

metrics = load_metrics()
churn, price, segments = metrics["churn"], metrics["price"], metrics["segments"]
best = churn["comparison"][churn["winner"]]
cards = st.columns(4)
cards[0].metric("Churn ROC-AUC", f"{best['ROC_AUC']:.3f}", border=True)
cards[1].metric("Churn recall", f"{best['recall']:.0%}", border=True)
cards[2].metric("Price model R²", f"{price['comparison'][price['winner']]['R2']:.3f}", border=True)
cards[3].metric("Customer segments", f"{segments['k']}", border=True)

st.subheader("Churn models")
st.caption(f"Winner: {churn['winner']}. Each model uses a cost-based decision threshold, so recall is favoured "
           "over precision: missing a customer who leaves costs more than one extra reminder.")
st.dataframe(comparison(churn, ["ROC_AUC", "PR_AUC", "recall", "precision", "F1", "cv_mean"]))

st.subheader("Price models")
st.caption(f"Winner: {price['winner']}. MAE and RMSE are in rupees; lower is better for both.")
st.dataframe(pd.DataFrame(price["comparison"]).T[["R2", "cv_mean", "MAE", "RMSE"]]
             .style.format({"R2": "{:.3f}", "cv_mean": "{:.3f}", "MAE": "₹{:,.0f}", "RMSE": "₹{:,.0f}"}))

st.subheader("Customer segments")
profiles = pd.DataFrame(segments["profiles"]).set_index("name")
st.dataframe(profiles[["customers", "recency", "frequency", "monetary", "return_rate", "action"]]
             .style.format({"recency": "{:.0f} days", "frequency": "{:.2f}", "monetary": "₹{:,.0f}",
                            "return_rate": "{:.0%}"}))

images = PROJECT / "images"
left, right = st.columns(2)
for column, name, caption in ((left, "churn.png", "Churn model evaluation"),
                              (right, "architecture.png", "App architecture")):
    if (images / name).exists():
        column.image(str(images / name), caption=caption)

footer()
