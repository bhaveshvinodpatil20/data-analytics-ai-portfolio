# DMart Retail Sales Analytics Dashboard

![Excel](https://img.shields.io/badge/Excel-217346)
![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-D8394C)

## Business Problem

Which sales regions and product categories drive revenue, and where do discounts and unit costs reduce profit? This project gives a retail manager an Excel dashboard for reporting and a Streamlit dashboard for exploring the same order lines.

## Dataset

The synthetic dataset covers January 2024 through December 2025. It represents 13 stores across North, South, East, West, and Central India, with 24 products across eight categories. Each row is one product on an order, which can contain multiple products. Each line includes order and store details, customer segment, product category, quantity, list price, discount, unit cost, and payment mode.

Sales activity is weighted toward weekends and the Holi and Diwali periods. Two items use above-price costs to demonstrate loss-making products. Seed 42 makes the results reproducible. The raw file contains 12,024 lines, with 384 intentionally affected lines, or about 3.2%. Cleaning leaves 12,000 lines and 5,565 distinct orders.

## Architecture

```mermaid
flowchart LR
    raw["Raw sales CSV"] --> clean["Clean CSV and cleaning log"]
    clean --> formulas["Excel Table and formulas"]
    formulas --> pivots["Manual PivotTables and PivotChart"]
    pivots --> dashboard["Excel reporting dashboard"]
    formulas --> dashboard
    dashboard -. "Shared KPI definitions" .-> hub["Streamlit dashboard"]
    clean --> hub
```

## Step-by-step workflow

1. **Create sales and reference CSVs.** Model Indian supermarket orders, store volumes, holiday periods, and payment modes so the dashboard has realistic patterns to investigate.
   *Screenshot placeholder for raw sales rows.*
2. **Clean and validate order lines.** Recover city and price from reference data, normalize dates and text, repair sign errors, and remove duplicates so totals use consistent inputs.
   *Screenshot placeholder for the cleaning report.*
3. **Build the Excel workbook.** Put source rows, lookups, formula summaries, and charts in six sheets so each reported value can be traced back to the clean rows.
   *Screenshot placeholder for the Excel dashboard.*
4. **Add PivotTables and shared controls.** Use the manual guide to compare regions and categories through the same slicers and timeline.
   *Screenshot placeholder for Pivots and its controls.*
   [Excel PivotTable guide](EXCEL_PIVOT_GUIDE.md)
5. **Explore the dashboard in Streamlit.** Narrow the date and customer segments to see how revenue, margin, product rankings, and discounts vary.
   *Screenshot placeholder for the filtered Streamlit view.*
6. **Import product and store references into Airtable.** Use separate tables to manage the details that many sales lines share.
   *Screenshot placeholder for the Airtable reference tables.*

### Airtable guide

The [Airtable CSV](data/airtable_import.csv) contains 24 products and 13 stores. A spreadsheet keeps repeated product and store names visible on every sales line for quick analysis. In Airtable, keep each product and store in its own table and link sales lines to those records. A store city or product category can then be maintained in one place.

```mermaid
flowchart LR
    export["Airtable reference CSV"] --> products["Products by product ID"]
    export --> stores["Stores by store ID"]
    lines["Sales Lines"] -->|Product link| products
    lines -->|Store link| stores
```

[Detailed Airtable import guide](../docs/AIRTABLE_GUIDE.md)

## Key Insights

- Net sales totaled **₹3,679,256.80** and gross profit reached **₹680,075.28**, an **18.48%** margin. The **5,565** distinct orders averaged **₹661.14**.
- **West** led regional revenue with **₹1,167,677.70**. **Dairy** had the lowest category margin at **9.31%**.
- Average daily revenue was **36.53% higher** in March, October, and November than on other dates in the reporting period. This compares full months associated with Holi and Diwali and does not isolate the holidays from other differences.
- **Toned Milk 1 L** lost **₹11,030.02**, and **Glucose Biscuits 300 g** lost **₹6,029.52**.
- **March 2025** led monthly revenue at **₹213,370.70**.

## How to run locally

From the repository root, run these commands using the Python 3.11 virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe 01-dmart-retail-excel/src/generate_data.py
.\.venv\Scripts\python.exe 01-dmart-retail-excel/src/clean_data.py
.\.venv\Scripts\python.exe 01-dmart-retail-excel/src/build_workbook.py
.\.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

Open [dmart_workbook_base.xlsx](dmart_workbook_base.xlsx) in desktop Excel to recalculate the formulas. For the manual PivotTable version, save a separate copy before following the [PivotTable guide](EXCEL_PIVOT_GUIDE.md).

## Live Demo

[Open the local Analytics Hub](http://localhost:8501) after starting Streamlit, then choose **DMart Retail** in the sidebar. Hosted demo coming soon.

## Skills demonstrated

- Reproducible synthetic data and business-rule validation
- Excel Tables, conditional aggregation, exact-match lookups, dropdowns, charts, and PivotTable design
- Profit, weighted margins, distinct order counts, and average order value
- Streamlit filters, Plotly charts, and CSV exports
- Product and store reference modeling for Airtable

## What I learned

An order number can occur on several lines, so a row count is useful for workload while order KPIs need distinct IDs. Margin calculations need the same distinction in weighting. Dividing total profit by total revenue keeps small lines from counting as much as large lines. The cleaning log also makes clear where a value came from a reference table instead of the original row.

## Interview Questions

1. **What is the grain of the data?** One product line in an order, identified by the order ID and product name.
2. **Why count distinct orders?** A basket can have multiple lines. Counting rows would inflate order volume and understate average order value.
3. **How is net sales revenue calculated?** Multiply quantity by unit price and then apply the line discount.
4. **How do you calculate overall margin?** Divide total gross profit by total net revenue to weight the result by revenue.
5. **How did you fix a missing city?** Join the store ID to the store master and restore its canonical city.
6. **How did you handle text prices?** Strip the INR prefix when a numeric value is present. Restore unreadable fixed list prices from the product master.
7. **When is SUMIFS useful here?** It sums revenue or profit only for lines matching the selected region and category.
8. **Why use INDEX/MATCH alongside XLOOKUP?** It demonstrates an exact-match lookup that also works in older Excel releases.
9. **How can one slicer control both PivotTables?** Give both PivotTables a shared source cache and select both under Report Connections.
10. **What does festive uplift measure?** It compares mean daily revenue during March, October, and November with the other dates, including days with zero matching sales.

## Authors

- Bhavesh Patil
- Raj Patil
