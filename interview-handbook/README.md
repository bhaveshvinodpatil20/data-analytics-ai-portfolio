# Interview Handbook

Preparation notes for data analyst interviews, built from the seven portfolio projects. Each project section gives a 30-second pitch, the numbers worth remembering and the questions an interviewer is likely to ask, with answers in our own words.

Practise the answers out loud. An interviewer cares less about the tool than about whether you can explain **the question, what you did with the data, what you found and what someone should do next**.

## Contents

1. [The 60-second introduction](#the-60-second-introduction)
2. [Project questions](#project-questions)
   - [Concept questions by project](#concept-questions-by-project)
3. [Excel](#excel)
4. [SQL](#sql)
5. [Power BI and DAX](#power-bi-and-dax)
6. [Tableau](#tableau)
7. [Python and pandas](#python-and-pandas)
8. [Statistics](#statistics)
9. [Retail and jewellery KPIs](#retail-and-jewellery-kpis)
10. [Behavioural questions](#behavioural-questions)
11. [Questions to ask the interviewer](#questions-to-ask-the-interviewer)

## The 60-second introduction

> I'm a final-year B.Tech Data Science student. With a teammate, I built a seven-project analytics portfolio that covers the whole workflow: cleaning raw data in Excel and Python, querying it with SQL, building dashboards in Power BI and Tableau, and using machine learning where it helps. My favourite project is SwarnaScope, a Tableau analysis of a jewellery chain. It shows how festivals, wedding season and the gold rate change what customers buy. I enjoy turning messy data into a clear recommendation, and I can explain results in Marathi, Hindi or English to anyone on the team.

Change the last project to the one closest to the company you are meeting.

## Project questions

Say clearly that the datasets are simulated (except WorldScope, which uses World Bank data). Interviewers respect this. Never present a simulated number as a real company's result.

### 1. DMart Retail — Excel

**Pitch:** I cleaned 12,024 supermarket order lines and built a six-sheet Excel dashboard with PivotTables, slicers and a timeline. It shows sales, margin and order value by region and category.

**Remember:** ₹36.8 lakh net sales · 18.48% margin · ₹661 average order · festive months 36.5% higher per day · two loss-making products.

| Likely question | Answer |
| --- | --- |
| What did you clean? | Missing cities and prices, mixed date formats, sign errors and duplicates. I logged every fix in a cleaning log so the numbers can be traced. |
| How did you find loss-making products? | A PivotTable of profit by product, sorted ascending. Toned Milk and Glucose Biscuits sold below cost, so I flagged them for a price or supplier review. |
| Why use a timeline and slicers? | A manager can filter by month, region or category without touching a formula. Every PivotTable connected to the slicer updates together. |
| Is "36.5% higher" caused by festivals? | No. It compares whole festive months with other days, so other differences are mixed in. I would need a proper comparison to claim cause. |

### 2. SecureBank — SQL

**Pitch:** I designed a seven-table banking database with 40,000 ledger postings and wrote reporting queries with joins, CTEs, window functions, views and stored procedures. Rule-based scoring flagged 12 suspicious postings.

**Remember:** 7 tables · 40,000 postings · 12 flagged across 5 accounts · highest risk was a ₹1,75,000 withdrawal at 02:15.

| Likely question | Answer |
| --- | --- |
| How did you calculate a running balance? | `SUM(amount) OVER (PARTITION BY account_id ORDER BY posted_at)`. The window keeps every row and adds the cumulative total. |
| Why rules instead of a model? | There were no labelled fraud cases. Rules are explainable, so an analyst can see exactly why a posting was flagged. |
| How did you speed up queries? | Indexes on the columns used in filters and joins, checked with `EXPLAIN` before and after. |
| View or stored procedure? | A view is a saved query you select from. A procedure runs steps with parameters, such as producing one account's statement. |

### 3. RailConnect — Python

**Pitch:** I built a Python reservation system with classes, file handling and exceptions, then analysed 6,000 bookings for demand, waitlists and cancellations.

**Remember:** 6,000 bookings · Chair Car 34.7% · Superfast waitlist 19.8% · cancellation rate 7.95% · median lead time 8 days.

| Likely question | Answer |
| --- | --- |
| Why use classes? | Trains, bookings and the reservation system each have their own data and rules. Classes keep that logic in one place and make it testable. |
| How do you stop two people booking the same seat? | A file lock around the booking file, so one update finishes before the next starts. |
| What would you tell the railway? | Superfast trains have the longest waitlists, and almost half of bookings happen within a week of travel. Extra coaches on those routes near the date would help most. |

### 4. WorldScope — Power BI

**Pitch:** I pulled World Bank data for 217 economies over 36 years, modelled it as a star schema and built a Power BI report with DAX measures, a country deep-dive page and tooltips.

**Remember:** 5.30 billion (1990) → 8.22 billion (2025) · growth slowed 1.74% → 0.91% · India 57.3 million ahead of China · 65+ share 6.1% → 10.4%.

| Likely question | Answer |
| --- | --- |
| What is a star schema? | One fact table of numbers (population by country and year) joined to dimension tables (country, year, indicator). It keeps the model simple and fast. |
| Calculated column or measure? | A column is computed row by row and stored. A measure is computed at query time for whatever filters are on the page. Totals and ratios should be measures. |
| How did you handle missing years? | I filled gaps with one documented rule and recorded how many values were filled or left blank in a data quality report, so anyone can check what was estimated. |

### 5. SwarnaScope — Tableau

**Pitch:** I analysed two years of sales and stock for a simulated four-store jewellery chain in Jalgaon district. The Tableau dashboards show where profit comes from, how festivals and the gold rate change demand and which stock has sat unsold.

**Remember:** ₹211.1 crore net sales · 7.66% margin · gold rate +44.8% → invoices −11.7% but sales +7.4% · pieces 13.9% lighter · Dhanteras 4.6× a normal day · ₹6.2 crore stock unsold for over a year · diamond 4.5% of sales but 12.1% of profit.

| Likely question | Answer |
| --- | --- |
| Gold got expensive and invoices fell. Why did sales still grow? | Each bill was worth more because the rate per gram rose, but customers bought lighter pieces to stay within budget. Weight sold fell 23.9% while rupee sales rose. |
| What is an LOD expression? | A calculation fixed at a level you choose, whatever is on the view. `{FIXED [Customer Id] : MIN([Invoice Date])}` gives every customer's first purchase date. |
| How should the shop use the ageing chart? | Necklaces hold most of the stock older than a year. Those pieces could be remade or offered in an exchange scheme before the next wedding season. |
| Why is margin only 7.66%? | Most of the bill is metal value, which earns very little. Profit comes from making charges and stones, so diamond jewellery earns far more per rupee. |

### 6. Smart Retail — Python EDA

**Pitch:** I cleaned and joined 39,130 order rows and explored revenue, discounts, delivery and returns with pandas, Plotly and hypothesis tests.

**Remember:** ₹42.4 crore revenue · electronics 77.5% · festive months +25.8% · 7+ day deliveries 50% return rate vs 7.5% for 1–3 days.

| Likely question | Answer |
| --- | --- |
| How did you treat outliers? | I flagged them with IQR and Z-score, then checked them. Valid bulk orders stayed in, because removing them would understate sales. |
| What does p = 0.640 mean for online vs store order value? | The difference is small enough to be explained by chance, so I would not claim one channel has bigger orders. |
| Does late delivery cause returns? | The data shows a strong association, not proof. I would test faster delivery on a few routes and compare return rates. |

### 7. IntelliMarket AI — Machine learning

**Pitch:** Continuing Project 6, I built a churn model, customer segments and an MRP prediction model, and deployed them in a Streamlit app that explains results in plain language.

**Remember:** churn ROC-AUC 0.805 with 93% recall · 3 RFM segments · gradient boosting price model R² 0.885.

| Likely question | Answer |
| --- | --- |
| Why focus on recall? | Missing a customer who is about to leave costs more than sending one extra reminder, so I chose the threshold that catches most churners. |
| What is RFM? | Recency, frequency and monetary value. Together they describe how recently, how often and how much a customer buys. |
| How did you avoid data leakage? | Imputation, scaling and encoding were fitted inside each cross-validation fold, never on the test data. |

## Concept questions by project

Short concept questions that each project helps you answer.

### 1. DMart Retail — Excel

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

### 2. SecureBank — SQL

1. **What is the ledger grain?** One posting for one account. A transfer has two postings with a shared reference.
2. **Why keep a foreign key on the counterparty?** It validates the recipient or sender account for the opposite transfer leg. It is optional for non-transfer postings.
3. **When would you use LEFT JOIN?** When you need every account or branch on the left even if it has no matching card or employee.
4. **How does HAVING differ from WHERE?** WHERE filters input rows. HAVING filters aggregate results after grouping.
5. **How do RANK and DENSE_RANK handle ties?** They both give tied values the same rank. RANK skips positions after ties, while DENSE_RANK continues without gaps.
6. **How do you reconstruct the balance after a posting?** Add the cumulative signed amount to the opening balance. Use timestamp and transaction ID to order ties consistently.
7. **Why can a composite index help a statement?** The account equality narrows the index, and the time range reads a contiguous set of that account's postings.
8. **Where is a recursive CTE useful here?** It creates a 12-month calendar so an account activity report can show months with zero postings.
9. **Why put both transfer legs in one database transaction?** A failure can roll back both balance changes and both ledger postings.
10. **Why combine fraud rules into a score?** It gives reviewers a consistent way to prioritize overlapping signals while preserving which rules fired.

### 3. RailConnect — Python

1. **What are the four OOP pillars?** Encapsulation groups state and behavior, abstraction presents a focused interface, inheritance shares behavior across related classes, and polymorphism lets subclasses respond differently through the same interface.
2. **When would you use a list or a tuple?** Use a list for a collection that changes, such as a growing set of results. Use a tuple for a fixed record or an immutable sequence.
3. **How do dictionaries and sets differ?** A dictionary maps keys to values, as the station index does. A set keeps unique values and supports efficient membership checks.
4. **When do `except`, `else` and `finally` run?** `except` handles matching exceptions, `else` runs on successful completion of the try block, and `finally` runs when leaving it.
5. **Why use `re.fullmatch` for PNRs?** It requires the entire string to conform to the ten-digit pattern, including its final character.
6. **What does a generator do?** It yields values on demand and resumes from its last position. The CLI can pass a generator of table rows to its formatter.
7. **What are `*args` and `**kwargs`?** They collect extra positional arguments into a tuple and extra keyword arguments into a dictionary, as the stage 4 quote function demonstrates.
8. **What does a context manager do?** It manages setup and cleanup around a block. Opening a CSV with `with` closes the file when the block ends, including on errors.
9. **Why use `Decimal` for fares?** It represents the decimal rates exactly and lets the fare rule specify how to round halves.
10. **How would you test FIFO promotion?** Fill confirmed and RAC capacity, create multiple waitlisted bookings, cancel a confirmed ticket and assert that the earliest eligible passengers move up in order.

### 4. WorldScope — Power BI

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

### 6. Smart Retail — Python EDA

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

### 7. IntelliMarket AI — Machine learning

1. **What is the bias–variance trade-off?** A rigid model misses patterns. A very flexible tree can change dramatically with the training sample.
2. **How do you detect overfitting?** Compare training and validation scores. A large persistent gap suggests reducing depth or complexity.
3. **How do Ridge and Lasso differ?** Ridge shrinks squared coefficients. Lasso penalizes absolute coefficients and can set some to zero.
4. **When does recall matter more than precision?** When losing a customer costs more than an extra reminder. Precision matters more for expensive incentives.
5. **What does ROC-AUC measure?** The chance a random churner outranks a random returning buyer, with half credit for ties.
6. **Where could leakage occur?** A September return on an August order could reveal later information. Check its recorded date before counting it.
7. **Why five folds?** Each training row gets one validation prediction and the spread shows sensitivity to the split.
8. **Why scale features?** Euclidean distance would otherwise give rupee amounts much more influence than fractional return rates.
9. **How did you choose k?** Inspect inertia and silhouette, then check whether the profiles support different actions.
10. **Why might trees beat linear regression?** A premium brand can add different amounts across product types. Trees capture those interactions automatically.
11. **What does permutation importance show?** It measures the score lost after shuffling a field. Correlated fields can mask each other.
12. **How did you handle imbalance?** Preserve class ratios in folds and use out-of-fold scores to tune the cost of false negatives against false positives.
13. **Why serialize a pipeline?** It keeps imputers, category mappings and scaling consistent between training and serving.
14. **What would you monitor after deployment?** Track input drift, MRP errors and recall once each 120-day window closes.
15. **Why use PR-AUC?** It shows how many flagged buyers truly churn as recall changes. Compare it with the cohort prevalence.

## Excel

| Question | Answer |
| --- | --- |
| VLOOKUP vs XLOOKUP? | XLOOKUP can look left, returns an exact match by default and has a built-in "not found" value. VLOOKUP needs the key in the first column and a column number. |
| SUMIFS example? | `=SUMIFS(Sales[Amount], Sales[Store], "Jalgaon", Sales[Month], ">="&DATE(2025,10,1))` adds Jalgaon sales from October 2025. |
| How do you remove duplicates safely? | Copy the data first, then use Data → Remove Duplicates on the columns that define a unique row. Or flag them with `COUNTIFS` so you can check before deleting. |
| What is a PivotTable for? | Summarising thousands of rows by any combination of fields in seconds, without writing formulas. |
| How do you make a dashboard update with new data? | Store the data as an Excel Table, so formulas and PivotTables extend when rows are added, then refresh. |
| Absolute vs relative reference? | `$A$1` stays fixed when copied; `A1` moves with the formula. |

## SQL

```sql
-- Top 3 categories by sales in each store
WITH store_sales AS (
    SELECT store_name, category, SUM(taxable_value) AS sales
    FROM sales
    GROUP BY store_name, category
)
SELECT *
FROM (
    SELECT *, RANK() OVER (PARTITION BY store_name ORDER BY sales DESC) AS rnk
    FROM store_sales
) ranked
WHERE rnk <= 3;
```

```sql
-- Month-on-month growth
SELECT month,
       sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY month))
             / LAG(sales) OVER (ORDER BY month), 1) AS growth_pct
FROM (SELECT month, SUM(taxable_value) AS sales FROM sales GROUP BY month) m;
```

```sql
-- Customers who bought in 2024 but not in 2025
SELECT DISTINCT customer_id FROM sales WHERE year = 2024
EXCEPT
SELECT DISTINCT customer_id FROM sales WHERE year = 2025;
```

| Question | Answer |
| --- | --- |
| WHERE vs HAVING? | WHERE filters rows before grouping; HAVING filters groups after aggregation. |
| INNER vs LEFT JOIN? | INNER keeps only matching rows. LEFT keeps every row from the left table and fills missing matches with NULL. |
| RANK vs DENSE_RANK vs ROW_NUMBER? | With a tie at first place: RANK gives 1, 1, 3; DENSE_RANK gives 1, 1, 2; ROW_NUMBER gives 1, 2, 3. |
| How do you find duplicates? | `GROUP BY` the columns that should be unique, `HAVING COUNT(*) > 1`. |
| Why is a query slow? | Often a missing index on a filter or join column, functions on indexed columns, or selecting more rows than needed. Check with `EXPLAIN`. |
| What is a CTE? | A named temporary result defined with `WITH`, used to break a long query into readable steps. |

## Power BI and DAX

```dax
Net Sales = SUM ( Sales[Taxable Value] )
Margin % = DIVIDE ( [Gross Profit], [Net Sales] )
Sales LY = CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
YoY % = DIVIDE ( [Net Sales] - [Sales LY], [Sales LY] )
Jalgaon Sales = CALCULATE ( [Net Sales], Stores[City] = "Jalgaon" )
```

| Question | Answer |
| --- | --- |
| What does CALCULATE do? | It evaluates a measure under changed filters. It is the most important DAX function. |
| Why use DIVIDE instead of `/`? | DIVIDE returns blank instead of an error when the denominator is zero. |
| What is Power Query for? | Cleaning and shaping data before it reaches the model: removing columns, fixing types, merging and appending tables. |
| Import vs DirectQuery? | Import copies data into the model and is fast. DirectQuery reads the source live, which suits very large or real-time data. |
| Why a separate date table? | Time-intelligence functions need one continuous date column marked as a date table. |

## Tableau

| Question | Answer |
| --- | --- |
| Dimension vs measure? | Dimensions are categories you slice by (store, category). Measures are numbers you aggregate (sales, weight). |
| Discrete vs continuous? | Discrete (blue) creates headers; continuous (green) creates an axis. |
| What are LOD expressions? | FIXED, INCLUDE and EXCLUDE calculate at a level independent of the view, for example each customer's first purchase. |
| Filter order? | Extract → data source → context → dimension → measure → table calculation filters. A FIXED LOD ignores dimension filters unless they are context filters. |
| Join vs relationship vs blend? | A join merges tables into one row set. A relationship keeps tables separate and joins at the right level for each view. A blend combines two data sources on a shared field. |
| Parameter? | A user-controlled value, for example a dropdown that switches a chart between sales, profit and weight. |

## Python and pandas

```python
import pandas as pd

sales = pd.read_csv("sales_clean.csv", parse_dates=["invoice_date"])
sales = sales.drop_duplicates()
sales["store_name"] = sales["store_name"].str.strip().str.title()

monthly = (sales.groupby(sales["invoice_date"].dt.to_period("M"))["taxable_value"]
                .sum()
                .pct_change()
                .mul(100)
                .round(1))

top = (sales.groupby(["store_name", "category"], as_index=False)["taxable_value"].sum()
            .sort_values("taxable_value", ascending=False)
            .groupby("store_name").head(3))
```

| Question | Answer |
| --- | --- |
| `loc` vs `iloc`? | `loc` selects by label, `iloc` by position. |
| `merge` vs `concat`? | `merge` joins on keys like SQL; `concat` stacks frames on top of or beside each other. |
| How do you handle missing values? | First find why they are missing. Then drop, fill with a sensible value or recover them from other columns, as we did for weight from metal value ÷ rate. |
| `apply` vs vectorised code? | Vectorised operations run on whole columns and are much faster; use `apply` only when there is no vectorised option. |

## Statistics

| Question | Answer |
| --- | --- |
| Mean vs median? | Median resists outliers. Use it for skewed data such as bill values. |
| What is a p-value? | The chance of seeing a result at least this extreme if there were really no effect. Below 0.05 is usually called significant. |
| Correlation vs causation? | Two things moving together does not prove one causes the other. A controlled test is needed for cause. |
| What is standard deviation? | How spread out values are around the mean. |
| How would you test whether a festival offer worked? | Compare stores or customers who got the offer with similar ones who did not, over the same period, and check the difference is larger than normal variation. |

## Retail and jewellery KPIs

| KPI | Meaning |
| --- | --- |
| Net sales | Sales after discounts, before GST. |
| Gross margin % | (Net sales − cost) ÷ net sales. |
| Average ticket (ATV) | Net sales ÷ number of bills. |
| Conversion rate | Bills ÷ walk-ins. |
| Like-for-like growth | Growth from stores open in both periods, so new stores do not inflate it. |
| Stock ageing | How long items have been in stock; old stock ties up cash. |
| Inventory turnover | Cost of goods sold ÷ average stock value. |
| Gold weight sold | Grams sold, which shows demand separately from rate changes. |
| Making-charge realisation | Making charges collected after discounts; in jewellery, much of the profit comes from here. |
| Old-gold exchange share | Sales paid with old gold, a sign of upgrade demand. |
| Repeat customer rate | Share of bills from returning customers. |

For a jewellery business, be ready to talk about the daily gold rate, purity (22K, 18K, 24K coins), making charges, BIS hallmarking, festival peaks (Gudi Padwa, Akshaya Tritiya, Dussehra, Dhanteras, Diwali) and the wedding season. Look up the latest rules before the interview rather than relying on memory.

## Behavioural questions

Answer with **STAR**: Situation, Task, Action, Result.

| Question | Example from the portfolio |
| --- | --- |
| Tell me about messy data you cleaned. | SwarnaScope billing data had duplicates, misspelt categories such as "Neckless" and "Payal", day-first dates and missing weights. I fixed each type with a rule, recovered weight from metal value ÷ rate and kept a log of every change. |
| Tell me about explaining results to a non-technical person. | For SwarnaScope I avoided model terms and said: "Gold got costlier, so customers bought lighter pieces. Bills went down but each bill was bigger." |
| Tell me about working in a team. | Bhavesh and I split the seven projects, reviewed each other's pull requests on GitHub and kept one style for READMEs and the Streamlit hub. |
| Tell me about a mistake. | In one analysis I first counted festival days wrongly because blank festival values were read as text. A check against the totals caught it, and I now validate every key number twice. |

## Questions to ask the interviewer

- Which reports does the team rely on most today, and how are they built?
- Where does the sales and stock data live: billing software, Excel or a database?
- What would a successful first three months look like in this role?
- Which decisions would you most like the data to help with this year?
