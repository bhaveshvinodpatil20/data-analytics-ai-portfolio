<div align="center">

# Data Analytics with AI — Project Portfolio

**Seven end-to-end analytics projects that turn Indian business and public data into dashboards, SQL reports and machine-learning models.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-MySQL%20%7C%20SQLite-336791?logo=mysql&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-PivotTables-217346)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX-F2C811)
![Tableau](https://img.shields.io/badge/Tableau-LOD-155A83?logo=tableau&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Cloud-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

### [🚀 Open the live Analytics Hub](https://data-analytics-ai-portfolio.streamlit.app) · [📊 Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory) · [🤖 IntelliMarket AI app](https://intellimarket-ml.streamlit.app/) · [🎯 Interview handbook](interview-handbook/README.md)

![Analytics Hub home page](docs/images/analytics_hub_home.png)

</div>

## Contents

- [At a glance](#at-a-glance)
- [What this portfolio shows](#what-this-portfolio-shows)
- [Project showcase](#project-showcase)
- [Headline findings](#headline-findings)
- [Skills by project](#skills-by-project)
- [Tech stack](#tech-stack)
- [How the portfolio fits together](#how-the-portfolio-fits-together)
- [Quick start](#quick-start)
- [Repository structure](#repository-structure)
- [About the data](#about-the-data)
- [Team](#team)

## At a glance

| 7 | 2 lakh+ | 6 | 53 | 2 |
| :---: | :---: | :---: | :---: | :---: |
| end-to-end projects | records cleaned and analysed | tools: Excel, SQL, Power BI, Tableau, Python, ML | automated tests | live web apps |

Every project starts from a business question, works through raw and messy data, and ends with a dashboard or model and a recommendation that a manager could act on. All seven run in one public [Streamlit Analytics Hub](https://data-analytics-ai-portfolio.streamlit.app).

## What this portfolio shows

```mermaid
flowchart LR
    q["Business question"] --> d["Raw data<br/>(generated, API, scraped)"]
    d --> c["Cleaning & validation<br/>logs every fix"]
    c --> a["Analysis<br/>Excel · SQL · pandas · statistics"]
    a --> v["Dashboards & models<br/>Power BI · Tableau · scikit-learn"]
    v --> r["Recommendation<br/>in plain language"]
    v --> h["Live Analytics Hub<br/>Streamlit Community Cloud"]
```

- **Business framing:** each README opens with the decision the analysis supports and the KPIs that answer it.
- **Data quality:** duplicates, misspellings, mixed date formats, sign errors and missing values are fixed by rule and counted in a cleaning log.
- **The full BI toolkit:** spreadsheets, SQL, Power BI, Tableau and Python are each used where they fit best.
- **Honest numbers:** every figure in the READMEs comes from the data in this repository and can be reproduced with seed 42.
- **Engineering habits:** reusable Python modules, pytest suites, version control through pull requests and a deployed app.

## Project showcase

<table>
<tr>
<td width="50%" valign="top">

### 1. DMart Retail Sales — Excel
<img src="01-dmart-retail-excel/images/dashboard_overview.png" width="100%" alt="DMart Excel dashboard">

**Question:** Which regions and categories drive revenue, and where do discounts erode margin?

**Built:** cleaned 12,024 order lines into a six-sheet Excel dashboard with PivotTables, slicers and a timeline.

**Result:** ₹36.8 lakh net sales at an 18.48% margin; festive months earned 36.5% more per day; two loss-making products flagged.

[README](01-dmart-retail-excel/README.md) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/DMart_Retail) · [Dashboard PDF](01-dmart-retail-excel/DMart_Retail_Dashboard.pdf)

</td>
<td width="50%" valign="top">

### 2. SecureBank — SQL
<img src="02-securebank-sql/images/hub_query_explorer.png" width="100%" alt="SecureBank query explorer">

**Question:** How can a bank report on account activity and prioritise unusual transactions?

**Built:** a seven-table banking database with 40,000 ledger postings, reporting queries, views, procedures and fraud rules.

**Result:** 12 of 40,000 postings flagged across 5 accounts, led by a ₹1,75,000 withdrawal at 02:15.

[README](02-securebank-sql/README.md) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/SecureBank_SQL) · [SQL scripts](02-securebank-sql/sql/)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 3. RailConnect — Python
<img src="03-railconnect-python/images/hub_analytics.png" width="100%" alt="RailConnect booking analytics">

**Question:** Can a passenger find a direct train, book a seat and track a PNR as the waitlist moves?

**Built:** an object-oriented reservation system with search, booking, PNR and cancellation, plus analysis of 6,000 bookings.

**Result:** Superfast trains had the highest waitlist rate (19.8%); 45.6% of bookings were made within a week of travel.

[README](03-railconnect-python/README.md) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/RailConnect) · [Tests](03-railconnect-python/tests/)

</td>
<td width="50%" valign="top">

### 4. WorldScope — Power BI
<img src="04-worldscope-powerbi/images/01-overview.png" width="100%" alt="WorldScope Power BI overview">

**Question:** Where is population growing, and how do age and urbanisation differ?

**Built:** World Bank data for 217 economies over 36 years, modelled as a star schema with DAX measures.

**Result:** world population rose from 5.30 to 8.22 billion (1990–2025) while annual growth slowed from 1.74% to 0.91%.

[README](04-worldscope-powerbi/README.md) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/WorldScope_Population) · [Dashboard PDF](04-worldscope-powerbi/images/WorldScope_dashboard.pdf)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 5. SwarnaScope Jewellery — Tableau
<img src="05-swarnascope-tableau/images/01_sales_overview.png" width="100%" alt="SwarnaScope Tableau dashboard">

**Question:** How do festivals, weddings and the gold rate shape a jewellery chain's sales and stock?

**Built:** cleaned 20,607 billing lines for a four-store chain and built two Tableau dashboards with calculated fields and an LOD expression.

**Result:** gold rose 44.8% and invoices fell 11.7%, yet sales grew 7.4% as pieces got 13.9% lighter; ₹6.2 crore of stock was over a year old.

[README](05-swarnascope-tableau/README.md) · [Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/SwarnaScope_Jewellery)

</td>
<td width="50%" valign="top">

### 6. Smart Retail — Python EDA
<img src="06-smart-retail-eda/images/hub_dashboard.png" width="100%" alt="Smart Retail EDA dashboard">

**Question:** How do promotions, delivery and repeat purchasing shape omnichannel sales?

**Built:** cleaned and joined 39,130 order rows; explored them with pandas, Plotly, outlier checks and hypothesis tests.

**Result:** ₹42.4 crore revenue; orders delivered in 7+ days had a 50% return rate against 7.5% for 1–3 days.

[README](06-smart-retail-eda/README.md) · [Live demo](https://data-analytics-ai-portfolio.streamlit.app/Smart_Retail_EDA) · [EDA report](06-smart-retail-eda/reports/smart_retail_eda.html)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 7. IntelliMarket AI — Machine learning
<img src="07-intellimarket-ml/images/hub_model_summary.png" width="100%" alt="IntelliMarket model summary">

**Question:** Which customers are likely to stop buying, and what should a product's MRP be?

**Built:** churn classification, RFM customer segments and MRP regression, deployed as a Streamlit app with AI-written explanations.

**Result:** churn ROC-AUC 0.81 with 93% recall; three customer segments; price model R² 0.885.

[README](07-intellimarket-ml/README.md) · [Live app](https://intellimarket-ml.streamlit.app/) · [Model card](07-intellimarket-ml/models/model_card.md)

</td>
<td width="50%" valign="top">

### Analytics Hub — Streamlit
<img src="05-swarnascope-tableau/images/hub_gold_price.png" width="100%" alt="Analytics Hub page">

**What it is:** one public web app with an interactive page for every project, with filters, KPI cards and charts.

**Built with:** Streamlit, Plotly and shared project modules; a pytest smoke test runs every page.

**Deployed:** on Streamlit Community Cloud, so anyone can explore the work without installing anything.

[Open the hub](https://data-analytics-ai-portfolio.streamlit.app) · [Hub code](hub/) · [Tests](tests/)

</td>
</tr>
</table>

## Headline findings

| Project | Finding | Why it matters |
| --- | --- | --- |
| SwarnaScope | Dhanteras 2025 sold ₹1.30 crore in one day, 4.6× an average day | Staff and stock must be planned around a few festival days |
| SwarnaScope | Diamond jewellery was 4.5% of sales but 12.1% of gross profit | A small category can carry a large share of profit |
| Smart Retail | 7+ day deliveries had a 50% return rate vs 7.5% for 1–3 days | Late-delivery routes are the first thing to fix |
| SecureBank | Rules flagged 12 of 40,000 postings for review | Explainable rules keep the review queue small and auditable |
| DMart | Festive months earned 36.5% more revenue per day | Promotions and stock should be front-loaded for Holi and Diwali |
| IntelliMarket | A cost-based threshold caught 93% of churners | Missing a leaving customer costs more than one extra reminder |
| WorldScope | Population declined in 49 economies in 2025 | Ageing and shrinking markets need different planning |

## Skills by project

| Skill | DMart | SecureBank | RailConnect | WorldScope | SwarnaScope | Smart Retail | IntelliMarket |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Data cleaning | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Excel & PivotTables | ✅ | | | | | | |
| SQL (joins, CTEs, windows) | | ✅ | | | | | |
| Power BI & DAX | | | | ✅ | | | |
| Tableau (LOD, calculated fields) | | | | | ✅ | | |
| pandas & EDA | ✅ | | ✅ | ✅ | ✅ | ✅ | ✅ |
| Statistics & hypothesis tests | | | | | | ✅ | ✅ |
| Machine learning | | | | | | | ✅ |
| Object-oriented Python & testing | | | ✅ | | | | ✅ |
| Interactive web app | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

## Tech stack

| Area | Tools |
| --- | --- |
| Spreadsheets | Microsoft Excel (PivotTables, slicers, timelines), openpyxl |
| Databases | MySQL 8, SQLite |
| Business intelligence | Power BI (Power Query, DAX, PBIP), Tableau Public |
| Python | pandas, NumPy, SciPy, Plotly, Matplotlib, seaborn, Jupyter |
| Machine learning | scikit-learn, joblib, Google Gemini for plain-language insights |
| Apps & delivery | Streamlit, Streamlit Community Cloud, Docker |
| Quality | pytest, Git and GitHub pull requests |

## How the portfolio fits together

```mermaid
flowchart TB
    subgraph data["Data sources"]
        gen["Python generators<br/>(seed 42)"]
        wb["World Bank API"]
        wiki["Wikipedia scrape"]
    end
    subgraph projects["Projects"]
        p1["01 Excel"]
        p2["02 SQL"]
        p3["03 Python"]
        p4["04 Power BI"]
        p5["05 Tableau"]
        p6["06 EDA"]
        p7["07 ML"]
    end
    gen --> p1 & p2 & p3 & p5 & p6
    wb --> p4
    wiki --> p3
    p6 -- "customer features" --> p7
    projects --> hub["Analytics Hub<br/>(Streamlit)"]
    hub --> cloud["Streamlit Community Cloud"]
    p5 --> tab["Tableau Public"]
```

The learning path runs **Excel → SQL → Python → EDA → Power BI → Tableau → Machine learning**, and Project 07 reuses the customer features built in Project 06.

## Quick start

**Windows (PowerShell)**

```powershell
git clone https://github.com/bhaveshvinodpatil20/data-analytics-ai-portfolio.git
cd data-analytics-ai-portfolio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

**macOS / Linux**

```bash
git clone https://github.com/bhaveshvinodpatil20/data-analytics-ai-portfolio.git
cd data-analytics-ai-portfolio
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run hub/Home.py
```

**Run the tests**

```bash
pytest -q tests                                   # every hub page runs
(cd 03-railconnect-python && pytest -q)           # reservation system
(cd 07-intellimarket-ml && pytest -q)             # ML pipeline and app
```

Each project README also explains how to rebuild its own data and outputs.

## Repository structure

```text
data-analytics-ai-portfolio/
├── 01-dmart-retail-excel/     # Excel dashboard, cleaning scripts, PDFs
├── 02-securebank-sql/         # MySQL & SQLite scripts, database, screenshots
├── 03-railconnect-python/     # reservation package, learning path, tests
├── 04-worldscope-powerbi/     # Power BI file and PBIP project, World Bank data
├── 05-swarnascope-tableau/    # Tableau workbook, build guide, data scripts
├── 06-smart-retail-eda/       # notebook, HTML report, EDA utilities
├── 07-intellimarket-ml/       # training pipeline, models, Streamlit app, tests
├── hub/                       # Streamlit Analytics Hub (Home + 7 pages)
├── interview-handbook/        # interview Q&A for every project and tool
├── tests/                     # hub smoke tests
├── docs/                      # guides and images
├── .streamlit/config.toml     # app theme
└── requirements.txt
```

Every project folder follows the same layout: `README.md`, `data/`, `src/`, `images/`, plus tool-specific files.

## About the data

- **Simulated data:** Projects 01, 02, 03, 05, 06 and 07 use realistic data generated in Python with a fixed seed (42), so every number can be reproduced. Company and store names are fictional or used only as a theme.
- **Real data:** Project 04 uses World Bank development indicators, pulled through the public API.
- **Messy on purpose:** raw files include duplicates, spelling variants, mixed date formats and missing values, so the cleaning steps reflect real work.

## Interview handbook

The [interview handbook](interview-handbook/README.md) turns the portfolio into interview preparation: a 60-second introduction, a pitch and likely questions for each project, and question banks for Excel, SQL, Power BI, Tableau, Python, statistics, retail KPIs and behavioural rounds.

## Team

| | Bhavesh Patil | Raj Patil |
| --- | --- | --- |
| Role | Co-author | Co-author |
| GitHub | [@bhaveshvinodpatil20](https://github.com/bhaveshvinodpatil20) | [@rajpatil1390](https://github.com/rajpatil1390) |
| LinkedIn | [Bhavesh Patil](https://www.linkedin.com/in/bhavesh-patil-436a5a392) | [Raj Patil](https://linkedin.com/in/raj-patil-223172290) |

Both authors worked across the portfolio through reviewed pull requests.

## License

Released under the [MIT License](LICENSE).

<div align="center">

⭐ If this portfolio helped you, consider giving it a star.

</div>
