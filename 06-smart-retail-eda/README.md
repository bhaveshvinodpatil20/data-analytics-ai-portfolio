# Smart Retail — Sales Insights & Analytics

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626)
![Streamlit](https://img.shields.io/badge/Streamlit-D8394C)
![Parquet](https://img.shields.io/badge/Apache-Parquet-546E7A)

## Business Problem

An Indian electronics, fashion and home retailer sells through its website, stores and app. The merchandising team needs to know where revenue comes from, how festive promotions affect demand and which delivery delays coincide with returns. The retention team needs to identify repeat buyers and create customer features it can reuse in Project 07.

## Dataset

The seed-42 simulation spans January 2023 to December 2025. Amounts are in INR. Each order can include multiple product lines.

- `data/customers.csv` has 5,000 customer profiles with age, gender, city tier, signup date, membership and acquisition channel.
- `data/products.csv` has 400 SKUs with category, brand tier, MRP, cost, rating, warranty, weight and launch year.
- `data/orders.csv` has 39,130 rows, including 767 exact duplicates. Each clean line is identified by `order_id` and `product_id`. A settled return has a `return_recorded_date` for time-aware features.
- `data/smart_retail_clean.parquet` contains 38,363 joined order lines from 27,565 orders. Selected optional fields in the raw files have 2% missing values per column, apart from return fields that apply only to returns.
- MRP varies with category, brand tier, warranty and product rating. October and November have higher discounts. Delivery and satisfaction influence return risk. Repeated returns and long gaps reduce simulated buying activity. Bulk orders reach 60 units per line, and the most expensive SKU is priced at ₹333,499.

Revenue is line sales net of full returns. Profit reverses the corresponding merchandise cost on returns and excludes shipping, fees and taxes. AOV divides net revenue by distinct order IDs. Return rate counts lines and repeat rate counts purchasing customers with two or more distinct orders.

### Reuse in Project 07

- **Price prediction.** Predict product-level `mrp` from raw catalogue attributes such as subcategory, brand tier, warranty and rating. Use one row per SKU and fit preprocessing on training products. Exclude cost because it is linked to MRP, and exclude order prices, discounts and derived revenue.
- **Customer churn.** Call `churn_snapshot(frame, "2025-07-01")` for customers with a purchase in the preceding 180 days. The label is one if they place zero orders in the following 90 days. Features include recency, changes in order counts, observed delivery time and mature return rate. The function uses recorded returns before the cutoff to compute monetary value. Compare models on later cutoffs with fully observed outcomes and keep the outcome windows out of feature construction.
- **Customer segmentation.** Call `rfm(frame, "2026-01-01")` to compute one recency, frequency and monetary (RFM) row per observed buyer. Consider a log transform for skewed measures and scale all clustering inputs. Keep the churn label and identifiers out of the clustering features.

## Architecture

### EDA workflow

```mermaid
flowchart LR
    A["Customer, product and order CSVs"] --> B["Clean, join and build features"]
    B --> C["Descriptive statistics"]
    C --> D["Visual analysis"]
    D --> E["Hypothesis tests"]
    E --> F["Insights and recommendations"]
    B --> G["Parquet for Project 07"]
```

### Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    PRODUCTS ||--o{ ORDERS : appears_in
    CUSTOMERS {
        string customer_id PK
        int city_tier
        date signup_date
        string membership
    }
    PRODUCTS {
        string product_id PK
        string category
        string brand_tier
        int mrp
    }
    ORDERS {
        string order_id PK
        string product_id PK, FK
        string customer_id FK
        date order_date
        int quantity
        float selling_price
        int returned
    }
```

### How I choose an outlier treatment

```mermaid
flowchart TD
    A["Flag with IQR or Z-score"] --> B{"Is the value valid in context?"}
    B -->|No| C["Check the source and correct it when possible"]
    C --> D{"Still invalid?"}
    D -->|Yes| E["Mark missing or exclude with a reason"]
    D -->|No| F["Keep the corrected value"]
    B -->|Yes| G["Keep bulk orders and premium SKUs in financial totals"]
    G --> H["Use a log axis or robust summaries for skew"]
```

### Which statistical test to use

```mermaid
flowchart TD
    A{"What is the business question?"}
    A -->|"Compare two group means"| B["Welch t-test"]
    A -->|"Check two categorical variables for association"| C["Chi-square test of independence"]
    A -->|"Compare means across three or more groups"| D["One-way ANOVA"]
    B --> E["Check group sizes, spread and independence"]
    C --> F["Check expected counts and independence"]
    D --> E
```

## Step-by-step workflow

1. Build the seed-42 source tables to reproduce the same product, customer and order patterns. _Screenshot to add — source row counts._
2. Inspect shapes, types, missing values and keys before joining. Remove exact duplicates and save a Parquet file for reuse. _Screenshot to add — missingness and merge checks._
3. Describe price, quantity and delivery, then plot distributions to see how skew changes the interpretation. _Screenshot to add — distributions._

   ![Selling-price distribution on a log scale](images/01_price_distribution.png)
4. Compare IQR and Z-score flags, then check extreme lines against their products and orders before deciding how to treat them. _Screenshot to add — flagged lines._

   ![Flagged counts by IQR and Z-score](images/04_outlier_comparison.png)
5. Compare revenue by category, channel and city tier, and look at return rate by delivery time to identify operational questions. _Screenshot to add — filtered revenue and delivery._

   ![Return rate by delivery band](images/08_delivery_returns.png)
6. Track monthly sales, year-over-year growth and festive uplift to distinguish recurring peaks from changes in annual sales. _Screenshot to add — year-over-year series._

   ![Monthly net revenue and year-over-year growth](images/09_monthly_revenue.png)
7. Compare Pearson and Spearman coefficients, then run three hypothesis tests for order value, returns and ratings. _Screenshot to add — live test result._

   ![Pearson and Spearman correlation heatmaps](images/11_correlations.png)
8. Build RFM features and first-purchase cohorts to understand repeat behavior and prepare a time-aware churn example. _Screenshot to add — RFM preview._

   ![First-purchase cohort retention heatmap](images/12_cohort_retention.png)

## Key Insights

- Net revenue was **₹424.05 million** and merchandise profit was **₹150.85 million**. Electronics contributed ₹328.59 million, about 77.5% of sales.
- Online led channel revenue at **₹147.60 million**, and Tier 1 led city tiers at **₹192.16 million**.
- Average monthly festive revenue was **25.8% higher** than in other months. The average line discount rose from **8.26%** to **18.29%**.
- The overall line return rate was **10.4%**. Orders delivered in 7+ days had a **50.0%** line return rate, compared with **7.5%** for 1–3 days. Review late-delivery routes before testing service changes.
- **85.8%** of the 4,746 purchasing customers placed at least two distinct orders.
- IQR flagged **1,153** quantity lines and Z-score flagged **257**. Keeping valid bulk orders preserves the sales totals.
- Online versus Store order value had **p = 0.640**. The tests found an association between channel and returns (**p = 1.51 × 10⁻¹⁴**) and evidence of rating differences across categories (**p = 0.00156**).
- Net revenue fell **11.6%** from 2024 to 2025, despite the festive uplift within the study period.
- **57.2%** of the 2,100 customers eligible at the July 2025 cutoff had no order in the next 90 days. On average, those customers had gone **77.3 days** since their last order, versus **64.3 days** for customers who bought again.

## How to run locally

Run these PowerShell commands from the portfolio root with the existing Python 3.11 environment.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe 06-smart-retail-eda/src/generate_data.py
.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 06-smart-retail-eda/notebooks/smart_retail_eda.ipynb
.venv\Scripts\python.exe -m nbconvert --to html --template classic --output-dir 06-smart-retail-eda/reports 06-smart-retail-eda/notebooks/smart_retail_eda.ipynb
.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

Read the [executed notebook](notebooks/smart_retail_eda.ipynb) on GitHub or download the [HTML report](reports/smart_retail_eda.html) to open in a browser.

## Live Demo

[Open Smart Retail in the local Analytics Hub](http://localhost:8501/Smart_Retail_EDA) after starting Streamlit.

## Skills demonstrated

- Reproducible simulation, join validation, missingness handling and Parquet export
- Descriptive statistics, robust outlier screening, time series and cohort analysis
- Pearson and Spearman correlation, Welch t-test, chi-square and one-way ANOVA
- Jupyter, seaborn, Matplotlib, Plotly, Streamlit and cutoff-based customer features

## What I learned

- A high price or quantity can be a valid business event. Seeing it in its product and order context helps decide what to keep.
- Order-level and line-level denominators answer different questions. Distinct orders matter for AOV and repeat purchasing.
- A model can accidentally learn a return that happened after its scoring cutoff. Return timestamps and delivery maturity make those features safer.
- A small p-value does not show how large or actionable the difference is. Pair each test with group summaries and consider an experiment before changing policy.

## Interview Questions

1. **When would you use median over mean?** Use median to describe a typical value in a skewed distribution. A small number of expensive orders can pull the mean upward.
2. **What is positive skewness?** The distribution has a longer right tail. In this dataset, premium items extend the price tail.
3. **How does the IQR method flag outliers?** Subtract Q1 from Q3, multiply by 1.5 and place fences below Q1 and above Q3. Treat flagged observations as candidates for review.
4. **Why might Z-score and IQR disagree?** Z-score uses the mean and standard deviation, which can shift substantially with large values. The quartiles used by IQR are more resistant to extremes.
5. **What does a p-value mean?** Under the null hypothesis and test assumptions, it is the probability of observing a test statistic as extreme as, or more extreme than, the one obtained.
6. **How do Type I and Type II errors differ?** A Type I error rejects a true null. A Type II error fails to reject a false null.
7. **When would you choose Spearman over Pearson?** Choose Spearman for a rank-based view of a monotonic relationship. Pearson measures linear association in the observed values.
8. **When is a chi-square test of independence appropriate?** Use it for two categorical variables with independent observations and adequate expected counts in the contingency table.
9. **What can a significant ANOVA tell you?** At least one group mean differs. Follow-up comparisons can identify which groups differ and account for multiple testing.
10. **How do you avoid target leakage in churn?** Compute each feature using data available before a fixed cutoff and construct the outcome from a later fully observed window.

## Authors

- Bhavesh Patil
- Raj Patil
