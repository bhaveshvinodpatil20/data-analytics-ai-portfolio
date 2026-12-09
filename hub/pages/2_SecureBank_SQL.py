import sqlite3
from threading import Lock

import plotly.express as px
import streamlit as st

from utils import footer, kpi_card, load_project_module, page_header


FOLDER = "02-securebank-sql"
project = load_project_module(FOLDER)
details = project.project_details()
st.set_page_config(page_title="SecureBank SQL", layout="wide")
page_header(details["title"], details["problem"])
st.caption("Synthetic 2025 ledger for a sample Indian banking network. Amounts are in rupees.")


@st.cache_resource
def database_build_lock():
    return Lock()


if not project.DB.is_file():
    try:
        with st.spinner("Building the local practice database"):
            with database_build_lock():
                if not project.DB.is_file():
                    generator = load_project_module(FOLDER, filename="generate_data")
                    generator.build_database()
    except (OSError, sqlite3.Error) as error:
        st.error(f"The practice database could not be built. {error}")
        st.stop()


@st.cache_data
def query_result(sql, database_modified):
    return project.run_query(sql)


version = project.DB.stat().st_mtime_ns
with st.sidebar:
    concept = st.selectbox("SQL concept", list(project.CONCEPTS))
    examples = dict(project.load_queries(project.CONCEPTS[concept]))
    question = st.selectbox("Business question", list(examples))

explorer, monitor, custom = st.tabs(["Query Explorer", "Fraud Monitor", "Try your own SELECT"])

with explorer:
    st.subheader(question)
    sql = examples[question]
    st.code(sql, language="sql")
    result = query_result(sql, version)
    st.dataframe(result, use_container_width=True, hide_index=True)
    if {"month", "total_debits"} <= set(result):
        st.plotly_chart(px.line(result, x="month", y="total_debits", markers=True,
                                labels={"month": "Month", "total_debits": "Debits (₹)"}),
                        use_container_width=True)
    elif {"city", "closing_balance"} <= set(result):
        st.plotly_chart(px.bar(result, x="city", y="closing_balance",
                               labels={"city": "Branch city", "closing_balance": "Closing balance (₹)"}),
                        use_container_width=True)
    elif {"transaction_at", "running_balance"} <= set(result) and len(result) > 1:
        st.plotly_chart(px.line(result, x="transaction_at", y="running_balance",
                                labels={"transaction_at": "Posting time", "running_balance": "Balance (₹)"}),
                        use_container_width=True)

with monitor:
    st.subheader("Transactions flagged for review")
    st.caption("Scores add rule weights. A flag indicates unusual activity and requires review.")
    _, fraud_sql = project.load_queries(project.FRAUD)[-1]
    flagged = query_result(fraud_sql, version)
    for column, (label, value) in zip(st.columns(4), [
        ("Flagged postings", len(flagged)),
        ("Accounts flagged", flagged["account_id"].nunique()),
        ("Scores of 3 or more", flagged["risk_score"].ge(3).sum()),
        ("Highest score", flagged["risk_score"].max() if not flagged.empty else 0),
    ]):
        with column:
            kpi_card(label, int(value))
    with st.expander("Risk rules and weights"):
        st.markdown(
            "- Rapid withdrawals within 10 minutes: **3**\n"
            "- Large debit relative to earlier customer debits: **3**\n"
            "- Posting from 01:00 through 04:59: **1**\n"
            "- Posting after at least 180 inactive days: **2**\n"
            "- Same-day transfers to at least four recently opened accounts: **3**"
        )
    if not flagged.empty:
        scores = flagged["risk_score"].value_counts().sort_index().rename_axis("risk_score").reset_index(name="postings")
        chart = px.bar(scores, x="risk_score", y="postings",
                       labels={"risk_score": "Risk score", "postings": "Flagged postings"},
                       title="Risk score distribution")
        chart.update_xaxes(dtick=1)
        st.plotly_chart(chart, use_container_width=True)
    st.dataframe(flagged, use_container_width=True, hide_index=True)

with custom:
    st.caption("Run one read-only SELECT. Results are limited to 200 rows and queries have a time limit.")
    with st.form("securebank_select"):
        statement = st.text_area("SQL statement", "SELECT city, ifsc_code FROM branches ORDER BY city;")
        submit = st.form_submit_button("Run SELECT")
    if submit:
        try:
            rows, truncated = project.run_query(statement, custom=True)
            st.dataframe(rows, use_container_width=True, hide_index=True)
            if truncated:
                st.info("Showing the first 200 rows.")
        except (ValueError, sqlite3.Error) as error:
            st.error(str(error))

footer()
