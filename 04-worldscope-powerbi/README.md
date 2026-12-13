# WorldScope — Global Population Analytics Dashboard

![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811) ![Python](https://img.shields.io/badge/Python-3.11-31599C) ![World Bank](https://img.shields.io/badge/World_Bank-1990–2025-146C63) ![Streamlit](https://img.shields.io/badge/Streamlit-Plotly-BC4762)

## Business Problem

Where is demand for schools, housing and care likely to change? A planner can compare population size with growth, urbanisation and age structure, then inspect one economy against the world benchmark. The web dashboard is ready to explore. The [Power BI build guide](powerbi_kit/DASHBOARD_BUILD_GUIDE.md) supports a manual Desktop build.

## Dataset

[World Bank World Development Indicators](https://databank.worldbank.org/source/world-development-indicators) via the [public API](https://api.worldbank.org/v2/country?format=json). The snapshot covers 217 economies across 36 years. The [indicator dictionary](data/powerbi/DimIndicator.csv) lists all 12 codes and units. Country metadata includes region, income group, capital and capital coordinates. Current classifications apply across the timeline.

The country table excludes all 79 aggregate entries. [World.csv](data/powerbi/World.csv) retains WLD separately. FactPopulationWide contains 7,812 economy-year rows. FactPopulation contains 93,744 economy-year-indicator rows, including blanks.

The model carries the last observation forward by at most two calendar years within the same economy and indicator. This bridges short gaps while limiting stale values. Leading gaps and later years in longer gaps stay blank. The [quality report](data/data_quality_report.csv) counts 91,993 observed country values, 1,136 fills and 615 remaining blanks. World life expectancy and fertility in 2025 use 2024 observations. A carried value can mask change.

## Architecture

```mermaid
flowchart LR
    A[World Bank API] --> B[Python cleaning] --> C[Star schema CSVs]
    C --> D[Power Query] --> E[Data model] --> F[DAX] --> G[Dashboard]
    G --> H[PDF]
    G -. Web replica .-> I[Hub]
    C --> I
```

```mermaid
erDiagram
    DimCountry ||--o{ FactPopulation : identifies
    DimYear ||--o{ FactPopulation : dates
    DimIndicator ||--o{ FactPopulation : describes
    DimCountry ||--o{ FactPopulationWide : identifies
    DimYear ||--o{ FactPopulationWide : dates
    DimYear ||--o{ World : benchmarks
```

```mermaid
flowchart TD
    A[Year slicer and country selection] --> B[Filter context]
    B --> C[Selected year]
    C --> D[Sum population for visible economies]
    C --> E[Read World total for the same year]
    D --> F[DIVIDE selected total by World total]
    E --> F
    F --> G[Population share card]
```

## Step-by-step workflow

1. **Fetch and clean.** Run [fetch_data.py](src/fetch_data.py) and [build_model.py](src/build_model.py) to preserve raw responses, separate aggregates and build both fact layouts. Follow [Power Query steps](powerbi_kit/POWER_QUERY_STEPS.md) to validate types before loading. Screenshot placeholder — `images/07-power-query.png`.
2. **Connect dimensions.** Follow [Data model](powerbi_kit/DATA_MODEL.md) so geography filters both facts and leaves the World benchmark intact. Screenshot placeholder — `images/08-data-model.png`.
3. **Create measures.** Add the [DAX measures](powerbi_kit/measures.dax) in order to calculate comparisons at the selected year. Screenshot placeholder — `images/09-dax.png`.
4. **Build Overview.** Compare the map with the ranked bar chart to see where population is concentrated. Screenshot placeholder — `images/01-overview.png`.
5. **Build Regional Analysis.** Pair the historical area chart with a matrix to identify which economies drive each region's total. Screenshot placeholder — `images/02-regional-analysis.png`.
6. **Build Country Deep Dive.** Add drill-through and a tooltip to keep country context while checking the World gap. Screenshot placeholders — `images/03-country-deep-dive.png` and `images/06-country-tooltip.png`.
7. **Build Demographics.** Compare age shares and play the income and longevity scatter to explore differences over time. Screenshot placeholder — `images/04-demographics.png`.
8. **Build AI Insights.** Inspect drivers and unusual years, check the results against the source series and [export the report](powerbi_kit/PUBLISH_AND_EXPORT.md) for offline review. Screenshot placeholder — `images/05-ai-insights.png`.

## Key Insights

- World population rose from 5.299 billion in 1990 to 8.215 billion in 2025. Annual growth slowed from 1.74% to 0.91%.
- India had 1,463,865,525 people in 2025, about 57.3 million more than China.
- The United Arab Emirates had the highest 2025 growth rate at 4.68%. Population declined in 49 economies.
- Thailand recorded the largest absolute urban share change from 2015 to 2025, up 15.85 percentage points.
- The World share aged 65+ rose from 6.07% to 10.40%. A simple straight-line fit to 2016–2025 world totals reaches 8.59 billion in 2030. This illustration ignores demographic changes and carries no official forecast status.

## How to run locally

From the repository root in PowerShell, use the existing Python 3.11 environment. Skip installation if dependencies are already present. For a fully offline rebuild, start with build_model.py. The fetch script also falls back to the saved JSON for each failed request after retries. A refresh can mix snapshot dates, so check lastupdated in the raw page headers.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe 04-worldscope-powerbi\src\fetch_data.py
.venv\Scripts\python.exe 04-worldscope-powerbi\src\build_model.py
.venv\Scripts\python.exe -m streamlit run hub\Home.py
```

Select WorldScope in the hub. The browser may need internet access for Plotly map boundaries. For Desktop, start with [the CSV imports](powerbi_kit/POWER_QUERY_STEPS.md), then apply the [theme](powerbi_kit/worldscope_theme.json).

## Live Demo

[Open WorldScope locally](http://localhost:8501/WorldScope_Population) after starting Streamlit on the default port. A public deployment is pending.

## Skills demonstrated

API pagination and retries, pandas reshaping, data quality checks, dimensional modelling, Power Query M, DAX filter context, report navigation, Plotly animation and simple linear regression.

## What I learned

Population totals can be added across economies within a year. Adding them across years counts people repeatedly. A separate World series also avoids treating an average of national percentages as the global rate. Keeping the fill counts visible helped explain why some indicators appear unchanged in the last year.

## Interview Questions

1. **When should I use Power Query or DAX?** Power Query shapes data during refresh. DAX measures respond to selections when the report runs.
2. **How does a calculated column differ from a measure?** An imported calculated column stores one result per row. A measure evaluates for each visual's filter context.
3. **What are row and filter context?** Row context identifies the current row in an iterator or calculated column. Filter context limits the rows visible to an expression.
4. **What does CALCULATE do?** It evaluates an expression under modified filters and can turn row context into filter context. The ten-year comparison replaces date filters while retaining geography.
5. **Why use a star schema?** Unique dimensions provide reusable labels and filters. Facts keep measurements at a clearly defined grain.
6. **Why single-direction relationships?** Dimension filters flow into facts without creating competing paths between the long and wide tables.
7. **How would you implement RLS?** Define roles under Manage roles, filter DimCountry by allowed region, test with View as and assign viewers to roles in the service. The World table stays visible unless separately restricted.
8. **DirectQuery or Import?** Import caches data for fast analysis and needs refreshes. DirectQuery queries a supported source during interaction. These CSVs use Import.
9. **Why use DIVIDE for growth?** It returns blank by default for a zero or missing denominator, including the first year's missing comparison.
10. **How does RANKX respect region filters?** ALLSELECTED on country names removes the current name row while retaining external selections. RANKX compares the visible populations and assigns equal ranks to ties.

## Authors

Bhavesh Patil and Raj Patil
