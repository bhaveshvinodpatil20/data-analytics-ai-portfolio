# Data Analytics with AI — Project Portfolio

Seven projects that turn Indian business and public data into reports, dashboards, and predictive models.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-336791?logo=postgresql&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-217346)
![Power BI](https://img.shields.io/badge/Power%20BI-977000)
![Tableau](https://img.shields.io/badge/Tableau-155A83?logo=tableau&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-D8394C?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-9E4F00?logo=scikitlearn&logoColor=white)
[![IntelliMarket Live Demo](https://img.shields.io/badge/IntelliMarket-Live%20Demo-FF4B4B?logo=streamlit&logoColor=white)](https://intellimarket-ml.streamlit.app/)
[![SwarnaScope on Tableau Public](https://img.shields.io/badge/SwarnaScope-Tableau%20Public-155A83?logo=tableau&logoColor=white)](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory)

**[Open the live Analytics Hub](https://data-analytics-ai-portfolio.streamlit.app)** · [Interview handbook](interview-handbook/README.md) · [SwarnaScope on Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory)

![Analytics Hub home page](docs/images/analytics_hub_home.png)

## About

We are Bhavesh Patil and Raj Patil, two students building an end-to-end analytics portfolio. The projects show how we frame business questions, prepare data, analyze results, and communicate findings through spreadsheets, SQL, dashboards, and machine learning.

## Projects

| # | Project | Domain | Tools | Concepts | Demo | Output | Code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DMart Retail | Retail | Excel | PivotTables, KPI dashboards | [Open](https://data-analytics-ai-portfolio.streamlit.app/DMart_Retail) | [Dashboard PDF](01-dmart-retail-excel/DMart_Retail_Dashboard.pdf) | [Code](01-dmart-retail-excel/src/) |
| 2 | SecureBank SQL | Banking | SQL | Joins, CTEs, window functions | [Open](https://data-analytics-ai-portfolio.streamlit.app/SecureBank_SQL) | [Query results](02-securebank-sql/images/) | [Code](02-securebank-sql/src/) |
| 3 | RailConnect | Rail transport | Python, pandas | Data cleaning, aggregation | [Open](https://data-analytics-ai-portfolio.streamlit.app/RailConnect) | [Booking analysis](03-railconnect-python/README.md#key-insights) | [Code](03-railconnect-python/src/) |
| 4 | WorldScope Population | Demographics | Power BI | Data modeling, DAX | [Open](https://data-analytics-ai-portfolio.streamlit.app/WorldScope_Population) | [Dashboard PDF](04-worldscope-powerbi/images/WorldScope_dashboard.pdf) | [Code](04-worldscope-powerbi/src/) |
| 5 | SwarnaScope Jewellery | Jewellery retail | Tableau, Python | Calculated fields, LOD, dashboards | [Open](https://data-analytics-ai-portfolio.streamlit.app/SwarnaScope_Jewellery) | [Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory) | [Code](05-swarnascope-tableau/src/) |
| 6 | Smart Retail EDA | Retail | Python, pandas, Plotly | Exploratory analysis, outlier detection | [Open](https://data-analytics-ai-portfolio.streamlit.app/Smart_Retail_EDA) | [EDA report](06-smart-retail-eda/reports/smart_retail_eda.html) | [Code](06-smart-retail-eda/src/) |
| 7 | IntelliMarket ML | Marketing | Python, scikit-learn | Feature engineering, model evaluation | [Open](https://data-analytics-ai-portfolio.streamlit.app/IntelliMarket_AI) | [Live app](https://intellimarket-ml.streamlit.app/) | [Code](07-intellimarket-ml/src/) |

## Learning Journey

```mermaid
flowchart LR
    excel["Excel"] --> sql["SQL"] --> python["Python"] --> eda["EDA"]
    eda --> powerbi["Power BI"] --> tableau["Tableau"] --> ml["Machine Learning + AI"]
```

## Portfolio Architecture

```mermaid
flowchart LR
    sources["Data sources"] --> processing["Python / SQL"]
    processing --> excel["Excel"]
    processing --> powerbi["Power BI"]
    processing --> tableau["Tableau"]
    processing --> hub["Streamlit Hub"]
    processing --> cloud["Streamlit Community Cloud"]
```

## Repository structure

```text
├── 01-dmart-retail-excel/
├── 02-securebank-sql/
├── 03-railconnect-python/
├── 04-worldscope-powerbi/
├── 05-swarnascope-tableau/
├── 06-smart-retail-eda/
├── 07-intellimarket-ml/
├── interview-handbook/    # interview Q&A for every project
├── docs/
├── hub/
│   ├── Home.py
│   ├── pages/
│   └── utils.py
├── .streamlit/
│   └── config.toml
├── tests/                # hub smoke tests
├── LICENSE
└── requirements.txt
```

Each project has a README and folders for data, source code, and images.

## How to run locally

From the repository root on Windows, use an existing Python 3.11 virtual environment at `.venv`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

With the environment activated, you can also run `streamlit run hub/Home.py`.

Run the tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests
cd 03-railconnect-python; ..\.venv\Scripts\python.exe -m pytest -q; cd ..
cd 07-intellimarket-ml; ..\.venv\Scripts\python.exe -m pytest -q; cd ..
```

## Interview handbook

[interview-handbook/](interview-handbook/README.md) turns the portfolio into interview preparation: a pitch and likely questions for each project, plus Excel, SQL, Power BI, Tableau, Python, statistics and retail KPI questions.

## Team & contributions

| Team member | Contributions |
| --- | --- |
| Bhavesh Patil | Portfolio co-author |
| Raj Patil | Portfolio co-author |

## Contact

- [Bhavesh Patil on GitHub](https://github.com/bhaveshvinodpatil20)
- [Raj Patil on GitHub](https://github.com/rajpatil1390)
