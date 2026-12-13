from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import footer, kpi_card, page_header

DATA = Path(__file__).resolve().parents[2] / "04-worldscope-powerbi" / "data" / "powerbi"
LABELS = {
    "SP.POP.TOTL": "Population", "SP.POP.GROW": "Growth", "SP.DYN.LE00.IN": "Life",
    "NY.GDP.PCAP.CD": "GDP", "SP.URB.TOTL.IN.ZS": "Urban",
    "SP.POP.0014.TO.ZS": "0–14", "SP.POP.1564.TO.ZS": "15–64",
    "SP.POP.65UP.TO.ZS": "65+",
}
COLORS = ["#146C63", "#31599C", "#CF6F35", "#8F5094", "#A18B22", "#428CA6", "#BC4762"]


def chart(fig):
    fig.update_layout(margin=dict(l=5, r=10, t=15, b=5), font_color="#18283A")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


st.set_page_config(page_title="WorldScope", layout="wide")
page_header("WorldScope", "Global population analytics · World Bank development indicators")
countries = pd.read_csv(DATA / "DimCountry.csv")
data = pd.read_csv(DATA / "FactPopulationWide.csv").rename(columns=LABELS)
data = data.merge(countries, on="country_key", validate="many_to_one")
world = pd.read_csv(DATA / "World.csv").rename(columns=LABELS).set_index("year")
latest = int(data.year.max())
year = st.slider("Snapshot year", 1990, latest, latest)
now = data[data.year == year].set_index("name")
w = world.loc[year]
cards = st.columns(4)
for card, label, field, scale, fmt in [
    (cards[0], "World population", "Population", 1e9, "{:.3f} B"),
    (cards[1], "Annual growth", "Growth", 1, "{:.2f}%"),
    (cards[2], "Life expectancy", "Life", 1, "{:.1f} years"),
    (cards[3], "Urban population", "Urban", 1, "{:.1f}%"),
]:
    with card:
        kpi_card(label, fmt.format(w[field] / scale) if pd.notna(w[field]) else "—")
st.caption("World cards use the published World series. Missing observations carry forward "
           "for up to two years. Remaining gaps are excluded from comparisons.")
quality = pd.read_csv(DATA.parent / "data_quality_report.csv")
life_year = quality.loc[(quality.scope == "World") & (quality.indicator_code == "SP.DYN.LE00.IN"),
                        "last_observed_year"].iloc[0]
if year > life_year and pd.notna(w.Life):
    st.caption(f"World life expectancy for {year} uses the {life_year} observation.")
left, right = st.columns([3, 2])
with left:
    st.subheader(f"Population by economy · {year}")
    mapped = now.dropna(subset=["Population"]).reset_index()
    mapped["log10 people"] = np.log10(mapped.Population)
    fig = px.choropleth(mapped, locations="iso3", color="log10 people", hover_name="name",
                         hover_data={"Population": ":,.0f", "log10 people": False},
                         color_continuous_scale=["#D6F2EC", "#39A89D", "#102D57"],
                         projection="natural earth")
    fig.update_coloraxes(colorbar=dict(title="People", tickvals=[4, 6, 8, 9],
                                       ticktext=["10k", "1M", "100M", "1B"]))
    fig.update_geos(showframe=False, showcoastlines=False)
    chart(fig)
with right:
    st.subheader("Ten largest populations")
    top = now.nlargest(10, "Population").iloc[::-1].reset_index()
    fig = px.bar(top, x="Population", y="name", orientation="h", text_auto=".3s",
                 color_discrete_sequence=COLORS, labels={"name": ""})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, top.Population.max() * 1.28])
    chart(fig)

st.subheader(f"What changed in {year}?")
growth = now.Growth.dropna()
if not growth.empty:
    st.write(f"{growth.idxmax()} recorded the fastest annual growth ({growth.max():.2f}%). "
             f"Population shrank in {growth.lt(0).sum()} of {len(growth)} reporting economies.")
base = max(1990, year - 10)
shift = (now.Urban - data[data.year == base].set_index("name").Urban).dropna()
if year > base and not shift.empty:
    place = shift.abs().idxmax()
    st.write(f"{place} had the largest urban share shift since {base} "
             f"({shift[place]:+.2f} percentage points).")
else:
    st.caption("Choose a later year to compare urban shares.")

st.subheader("Regional population since 1990")
history = data[data.year <= year]
regions = history.groupby(["year", "region"], as_index=False).Population.sum(min_count=1)
fig = px.line(regions, x="year", y="Population", color="region", color_discrete_sequence=COLORS)
fig.update_layout(legend=dict(orientation="h", y=-0.2, title=""))
chart(fig)

st.subheader("Life expectancy and income · full timeline")
st.caption("Press Play or drag the animation slider independently of the snapshot. "
           "Bubble area represents population. GDP uses a logarithmic scale.")
points = data.dropna(subset=["Life", "GDP", "Population"]).sort_values("year")
fig = px.scatter(points, x="GDP", y="Life", size="Population", color="region",
                 animation_frame="year", animation_group="iso3", hover_name="name",
                 labels={"GDP": "GDP per person (current USD)", "Life": "Life expectancy (years)"},
                 log_x=True, range_x=[points.GDP.min() * .8, points.GDP.max() * 1.2],
                 range_y=[points.Life.min() - 3, points.Life.max() + 3],
                 color_discrete_sequence=COLORS, size_max=48, height=610)
fig.update_layout(legend=dict(orientation="h", y=1.03, title=""))
chart(fig)

st.subheader(f"Age structure · {year}")
names = sorted(now.index)
a, b = st.columns(2)
first = a.selectbox("First economy", names, index=names.index("India"))
others = [name for name in names if name != first]
second = b.selectbox("Second economy", others, index=others.index("Japan") if "Japan" in others else 0)
ages = now.loc[[first, second], ["0–14", "15–64", "65+"]]
if ages.isna().any().any():
    st.caption("Incomplete age coverage. Missing segments are omitted.")
chart(px.bar(ages.reset_index(), x=list(ages.columns), y="name", orientation="h",
             color_discrete_sequence=COLORS, labels={"value": "Population (%)", "name": "",
             "variable": "Age"}, range_x=[0, 100], height=260, text_auto=".1f"))

st.subheader("World population to 2030")
sample = world.Population.dropna().tail(10)
model = np.poly1d(np.polyfit(sample.index, sample, 1))
st.write(f"**Simple projection · {model(2030) / 1e9:.2f} billion in 2030.** "
         f"A straight line fitted to {sample.index.min()}–{sample.index.max()} world totals "
         "ignores changes in fertility, mortality and migration. This is an illustration, "
         "not an official forecast.")
fig = px.line(sample.reset_index(), x="year", y="Population", color_discrete_sequence=COLORS)
fig.add_scatter(x=[sample.index.max(), 2030], y=[sample.iloc[-1], model(2030)],
                mode="lines+markers", line=dict(dash="dash", color=COLORS[2]), name="Simple projection")
chart(fig)
footer()
