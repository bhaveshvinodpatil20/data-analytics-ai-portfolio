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

## About

We are Bhavesh Patil and Raj Patil, two students building an end-to-end analytics portfolio. The projects show how we frame business questions, prepare data, analyze results, and communicate findings through spreadsheets, SQL, dashboards, and machine learning.

## Projects

| # | Project | Domain | Tools | Concepts | Live Demo | Code |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DMart Retail | Retail | Excel | PivotTables, KPI dashboards | Coming soon | [Code](01-dmart-retail-excel/src/) |
| 2 | SecureBank SQL | Banking | SQL | Joins, CTEs, window functions | Coming soon | [Code](02-securebank-sql/src/) |
| 3 | RailConnect | Rail transport | Python, pandas | Data cleaning, aggregation | Coming soon | [Code](03-railconnect-python/src/) |
| 4 | WorldScope Population | Demographics | Power BI | Data modeling, DAX | Coming soon | [Code](04-worldscope-powerbi/src/) |
| 5 | StayScope | Hospitality | Tableau | Geographic analysis, dashboard filters | Coming soon | [Code](05-stayscope-tableau/src/) |
| 6 | Smart Retail EDA | Retail | Python, pandas, Plotly | Exploratory analysis, outlier detection | Coming soon | [Code](06-smart-retail-eda/src/) |
| 7 | IntelliMarket ML | Marketing | Python, scikit-learn | Feature engineering, model evaluation | [Live Demo](https://intellimarket-ml.streamlit.app/) | [Code](07-intellimarket-ml/src/) |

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
    processing --> hf["Hugging Face Space"]
```

## Repository structure

```text
├── 01-dmart-retail-excel/
├── 02-securebank-sql/
├── 03-railconnect-python/
├── 04-worldscope-powerbi/
├── 05-stayscope-tableau/
├── 06-smart-retail-eda/
├── 07-intellimarket-ml/
├── interview-handbook/
├── docs/
├── hub/
│   ├── Home.py
│   ├── pages/
│   └── utils.py
├── .streamlit/
│   └── config.toml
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

## Team & contributions

| Team member | Contributions |
| --- | --- |
| Bhavesh Patil | Portfolio co-author |
| Raj Patil | Portfolio co-author |

## Contact

- [Bhavesh Patil on GitHub](https://github.com/bhaveshvinodpatil20)
- [Raj Patil on GitHub](https://github.com/rajpatil1390)
