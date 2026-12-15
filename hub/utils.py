from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import streamlit as st


REPO_ROOT = Path(__file__).resolve().parent.parent


def load_project_module(folder, filename="project"):
    # Load by file path so numbered folder names need no changes to Python's import path.
    source = REPO_ROOT / folder / "src" / f"{filename}.py"
    spec = spec_from_file_location(f"{folder}.{filename}", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_project(folder):
    return load_project_module(folder).project_details()


def page_header(title, description):
    st.title(title)
    st.write(description)


def inr_short(value):
    """Format rupees compactly in Indian units so KPI cards never truncate."""
    if value is None or value != value:
        return "—"
    for size, unit in ((1e7, " Cr"), (1e5, " L")):
        if abs(value) >= size:
            return f"₹{value / size:,.2f}{unit}"
    return f"₹{value:,.0f}"


def kpi_card(label, value, delta=None):
    st.metric(label, value, delta, border=True)


def footer():
    st.divider()
    st.caption("Bhavesh Patil & Raj Patil")


def show_project(folder):
    project = load_project(folder)
    st.set_page_config(page_title=project["title"])
    page_header(project["title"], project["problem"])
    st.caption(project["tools"])
    st.info(project["status"])
    footer()
