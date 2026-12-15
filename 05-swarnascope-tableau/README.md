# SwarnaScope: Jewellery Retail Sales & Inventory Analytics

![Tableau](https://img.shields.io/badge/Tableau-Public-155A83?logo=tableau&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![pandas](https://img.shields.io/badge/pandas-data%20cleaning-150458)

> Tableau dashboards that show how festivals, weddings and the gold rate shape a jewellery chain's sales and stock.

**[Live demo](https://data-analytics-ai-portfolio.streamlit.app/SwarnaScope_Jewellery)** · [Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory) · [Tableau workbook](SwarnaScope_Jewellery_Analytics.twbx) · [Build guide](TABLEAU_BUILD_GUIDE.md) · [Interview notes](../interview-handbook/README.md#5-swarnascope--tableau)

![Tableau Sales Overview dashboard](images/01_sales_overview.png)

## Business Problem

A four-store jewellery chain in Jalgaon district wants to know where its sales and profit come from, how festivals and wedding seasons drive demand, how a rising gold rate changes what customers buy, and how much stock has been sitting in showrooms for too long. The Tableau dashboards answer these questions for the owner and store managers.

## Dataset

The data is simulated with seed 42 and covers January 2024 to December 2025. The chain is fictional and the metal rates are illustrative, not market quotes.

- `sales_raw.csv`: 20,607 invoice lines with deliberate data-quality problems.
- `sales_clean.csv`: 20,403 clean lines from 9,325 invoices and 4,307 customers across 4 stores (Jalgaon Flagship, Bhusawal, Chalisgaon, Jamner) and 10 categories.
- `metal_rates.csv`: daily rate per gram for 24K, 22K and 18K gold and silver.
- `inventory.csv`: 3,200 pieces in stock on 31 December 2025 with days in stock.
- `stores.csv`: store reference with coordinates.

Each line holds weight, rate, metal value, making charges, stone value, discount, 3% GST, cost, occasion (Wedding, Festival, Daily Wear, Gift, Investment) and payment mode, including old gold exchange. **Net sales** means taxable value before GST. Gross profit is net sales less metal, karigar and stone cost.

Demand follows the local calendar: Gudi Padwa, Akshaya Tritiya, Dussehra, Dhanteras and Diwali Padwa peaks, wedding months, low demand in the monsoon, Pitru Paksha and Kharmas, and lighter pieces when gold is expensive.

## Architecture

```mermaid
flowchart LR
    gen["generate_data.py"] --> raw["Raw CSVs"]
    raw --> clean["clean_data.py + cleaning log"]
    clean --> csv["Tableau-ready CSVs"]
    csv --> t1["Sales Overview"]
    csv --> t2["Gold Price & Demand"]
    csv --> t3["Inventory Health"]
    t1 & t2 & t3 --> pub["Tableau Public"]
```

## Step-by-step workflow

1. **Generate data.** `python src/generate_data.py` writes the raw files.
2. **Clean and validate.** `python src/clean_data.py` removes 204 duplicate lines, standardises store names and categories (for example Neckless → Necklace, Payal → Silver Anklets), parses day-first dates, fixes negative weights, recovers missing weights from metal value ÷ rate and labels missing payment modes as Unknown. Each fix is counted in `data/clean/cleaning_log.csv`.
3. **Build in Tableau.** Follow the [Tableau build guide](TABLEAU_BUILD_GUIDE.md) for the data relationships, calculated fields, LOD expression, parameter, sheets and dashboards.
4. **Publish.** Save to Tableau Public and add screenshots to `images/`.

## Screenshots

| | |
| --- | --- |
| ![Analytics Hub: sales overview](images/hub_dashboard.png) | ![Analytics Hub: gold price and demand](images/hub_gold_price.png) |
| *Analytics Hub: sales overview* | *Analytics Hub: gold price and demand* |

## Key Insights

- Net sales were **₹211.1 crore** over two years with **₹16.2 crore** gross profit, a **7.66%** margin, across 9,325 invoices.
- 2025 sales rose **7.4%** even though invoices fell **11.7%**. The average 22K rate rose 44.8% (₹6,712 to ₹9,718 per gram). The average 22K piece became **13.9% lighter** (15.9 g to 13.7 g), and gold sold by weight fell 23.9% (129.2 kg to 98.3 kg).
- Wedding purchases made up **67.7%** of sales. Necklaces (32.4%) and bangles (19.2%) were the two largest categories.
- Diamond jewellery was only **4.5%** of sales but **12.1%** of gross profit, at a 20.8% margin. Gold coins earned the lowest margin at 3.0%.
- **Dhanteras 2025** brought in ₹1.30 crore in one day, **4.6×** an average non-festival day (₹28.3 lakh). Akshaya Tritiya was about 3.5× in both years.
- Jalgaon Flagship produced **44.7%** of sales. UPI was the largest payment mode at 33.9%, and old gold exchange paid for 18.8% of sales value.
- Repeat customers placed **53.8%** of invoices.
- Of ₹51.3 crore in stock, **₹6.2 crore (12.1%)** has been unsold for over a year, led by necklaces at ₹3.83 crore. These pieces are candidates for remaking or an exchange offer before the next wedding season.
- Monsoon and Pitru Paksha months were the weakest. July 2024 sold ₹3.98 crore against ₹15.22 crore in May 2024.

## How to run locally

```powershell
.\.venv\Scripts\python.exe 05-swarnascope-tableau\src\generate_data.py
.\.venv\Scripts\python.exe 05-swarnascope-tableau\src\clean_data.py
```

Then open `SwarnaScope_Jewellery_Analytics.twbx` in Tableau Public Desktop, or rebuild it from the CSVs in `data/clean/` with the build guide.

## Dashboards

The workbook `SwarnaScope_Jewellery_Analytics.twbx` holds 8 worksheets and 2 dashboards built in Tableau Public Desktop.


![Gold Price and Inventory](images/02_gold_price_inventory.png)

## Tableau Public

[View the interactive dashboards on Tableau Public](https://public.tableau.com/app/profile/raj.patil8469/viz/SwarnaScope_Jewellery_Analytics/GoldPriceandInventory)

## Authors

- Bhavesh Patil
- Raj Patil
