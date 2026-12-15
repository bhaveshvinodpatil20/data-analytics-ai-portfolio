import streamlit as st

from utils import footer, load_project, page_header


PROJECTS = [
    ("01-dmart-retail-excel", "pages/1_DMart_Retail.py"),
    ("02-securebank-sql", "pages/2_SecureBank_SQL.py"),
    ("03-railconnect-python", "pages/3_RailConnect.py"),
    ("04-worldscope-powerbi", "pages/4_WorldScope_Population.py"),
    ("05-swarnascope-tableau", "pages/5_SwarnaScope_Jewellery.py"),
    ("06-smart-retail-eda", "pages/6_Smart_Retail_EDA.py"),
    ("07-intellimarket-ml", "pages/7_IntelliMarket_AI.py"),
]

st.set_page_config(page_title="Analytics Hub", layout="wide")
page_header(
    "Analytics Hub",
    "Explore seven projects across Indian retail, banking, rail, demographics, jewellery and marketing.",
)

columns = st.columns(2)
for index, (folder, page) in enumerate(PROJECTS):
    project = load_project(folder)
    with columns[index % len(columns)].container(border=True):
        st.subheader(project["title"])
        st.write(project["problem"])
        st.caption(f'{project["tools"]} · {project["status"]}')
        if page:
            st.page_link(page, label=f'Open {project["title"]}')

footer()
