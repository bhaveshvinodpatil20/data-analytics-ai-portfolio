# IntelliMarket AI — Integrated Machine Learning Business Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11-blue) ![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-1.45.1-red)
[![IntelliMarket Live Demo](https://img.shields.io/badge/IntelliMarket-Live%20Demo-FF4B4B?logo=streamlit&logoColor=white)](https://intellimarket-ml.streamlit.app/)

## Business Problem

A retail team wants to check proposed catalog prices, decide who should receive a reminder and design campaigns for customers with different shopping habits. This is the **EDA → ML continuation of [Project 06](../06-smart-retail-eda/)**. The catalog model estimates MRP in rupees. It cannot tell us which price maximizes profit.

## Dataset

The [Smart Retail data](../06-smart-retail-eda/data/) covers January 2023 through December 2025. Training uses the cleaned Parquet file and customer and product tables from Project 06, restored from commit `8bccc17`. The simulation uses seed 42.

|File|Grain|Use|
|---|---|---|
|smart_retail_clean.parquet|38,366 lines in 27,565 orders|Collapse each basket before counting purchases|
|customers.csv|5,000 customers|Signup, membership and city tier|
|products.csv|400 products|MRP plus eight predictors|

We use 4,532 customers who ordered before 1 September 2025. A churn label of 1 means **no purchase from 1 September through 29 December 2025 inclusive**. The 120-day window excludes 30 December. Returned orders still count as purchases.

## Architecture

```mermaid
flowchart LR
 A[Problem] --> B[Project 06 data] --> C[Features] --> D[Train]
 D --> E[Evaluate with folds] --> F[Tune model or threshold]
 F --> G[Check holdout] --> H[Save pipelines] --> I[Deploy Streamlit] --> J[AI insights]
```

### Churn timeline

```mermaid
flowchart LR
 A[Observation from 1 Jan 2023 through 31 Aug 2025] --> B[Cutoff 1 Sep 2025]
 B --> C[Prediction window through 29 Dec 2025]
 C --> D{Any purchase?}
 D -->|Yes| E[0 - active]
 D -->|No| F[1 - churn]
```

The cutoff keeps the answer out of the inputs. We use gross spend so later refunds cannot change past value. A return counts only when recorded before cutoff. We treat ratings as available at delivery, mask outcomes for undelivered orders and assume membership and city tier are static. A production system would need dated snapshots of those fields and raw event timestamps to verify these assumptions.

### App architecture

```mermaid
flowchart TD
 S[Streamlit] --> P[Local pipelines and metrics]
 P --> R[Price and churn scores or segment profiles]
 R --> Q{Insight requested with key?}
 Q -->|Yes| G[Gemini]
 Q -->|No| T[Local templates]
 G -->|Error or empty response| T
 G -->|Success| V[Display commentary]
 T --> V
```

### Which metric when?

```mermaid
flowchart TD
 A{Business question} -->|Price| B{Error cost}
 B -->|Typical rupees| C[MAE]
 B -->|Large misses| D[RMSE]
 A -->|Churn| E{Decision}
 E -->|Avoid missed churn| F[Recall]
 E -->|Limit wasted contacts| G[Precision]
 E -->|Compare rankings| H[ROC-AUC and PR-AUC]
 A -->|Customer groups| I[Silhouette and elbow plus campaign fit]
```

## Step-by-step workflow

1. **Frame the decisions.** Inspect product and customer keys in [notebook 01](notebooks/01_ml_problem_framing.ipynb) to prevent large baskets from inflating frequency.
   _Screenshot placeholder — input shapes and date audit._

2. **Estimate MRP.** [Notebook 02](notebooks/02_price_regression.ipynb) uses category, subcategory, brand tier, warranty, rating, rating count, weight and launch year. Excluding cost and realized sales keeps the estimate usable before quoting.
   _Screenshot placeholder — [holdout predictions and residuals](images/price.png)._

3. **Build risk scores.** [Notebook 03](notebooks/03_churn_classification.ipynb) measures days since last order, orders, spend, basket value, returns, delivery time, ratings, discounts, tenure, membership, city tier and channel shares. Last gap minus mean gap captures slowing activity. Tune outreach on training folds to protect the holdout.
   _Screenshot placeholder — [confusion matrix and ROC](images/churn.png)._

4. **Design campaigns.** [Notebook 04](notebooks/04_customer_segmentation.ipynb) log-transforms RFM and scales it alongside return rate and mean discount. Compare k from 2 to 8, check the [elbow](images/selection.png) and use silhouette to choose a partition. PCA projects the result for inspection.
   _Screenshot placeholder — [PCA](images/segments.png) and [Ward tree](images/ward.png)._

5. **Package and test.** Save preprocessing with each estimator so the app applies the training transformations. Copy only the runtime files into the app folder.
   _Screenshot placeholder — local dashboard and offline report._

## Key Insights

Both supervised tasks reserve 20% for testing with seed 42. Within the training split, each fold fits its own median and most-frequent imputers, numeric scaling and one-hot encoding. We select by five-fold mean validation score. See [metrics](models/metrics.json) and the [model card](models/model_card.md).

### MRP on 80 products

|Model|MAE ₹|RMSE ₹|R²|CV R² mean ± SD|
|---|---:|---:|---:|---:|
|Linear regression|7,538|11,154|.723|.555 ± .093|
|Ridge|7,347|10,996|.731|.568 ± .100|
|Lasso|7,540|11,159|.723|.555 ± .093|
|Random forest|2,963|7,512|.874|.832 ± .067|
|**Gradient boosting**|2,947|7,189|.885|.893 ± .037|
|Tuned gradient boosting|3,012|7,218|.884|.892 ± .037|

Six RandomizedSearchCV trials failed to improve validation R². Keep the original fit. [Permutation importance](images/price_drivers.png) highlights brand tier, subcategory and warranty. Review unusual combinations manually. The 90th percentile of absolute out-of-fold errors was ₹13,794 and covered 74 of 80 holdout prices. This pooled prediction band can be too wide for inexpensive items.

### Churn on 907 customers

|Model|Cutoff|Accuracy|Precision|Recall|F1|ROC-AUC|PR-AUC|CV ROC-AUC mean ± SD|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Logistic regression|.35|.716|.709|.943|.810|.813|.884|.804 ± .012|
|Decision tree|.30|.699|.700|.928|.798|.784|.869|.789 ± .008|
|**Random forest**|.40|.719|.716|.931|.810|.805|.876|.807 ± .013|
|Gradient boosting|.35|.706|.704|.935|.803|.804|.878|.806 ± .010|

Churn prevalence was 64.1%. Stratified folds preserve the class mix. We assumed one missed churner costs two unnecessary contacts and minimized that cost on out-of-fold scores. At 40% risk, the forest caught 542 churners and missed 40. It correctly left 110 returning buyers alone and flagged 215. Recall matters because missed buyers receive no retention offer. Start with inexpensive reminders and measure incremental orders against a control group.

Logistic regression had the highest test ROC-AUC. The small validation lead for the forest warrants a later cohort check. [Recency, frequency and tenure](images/churn_drivers.png) drive ranking. The app changes one field at a time to a sample median to illustrate sensitivity. These estimates do not establish cause.

### Campaign groups

KMeans peaked at a sampled silhouette of .271 for three groups. On a separate comparison sample of 600 from the same cohort, KMeans scored .281, Ward agglomeration .264 and DBSCAN .048 after excluding 160 noise points. Treat the boundaries as tentative.

|Segment|Buyers|Mean days since order|Mean orders|Mean gross ₹|Return rate|Action and measure|
|---|---:|---:|---:|---:|---:|---|
|Dormant shoppers|1,679|433|2.35|22,127|2%|Test reminders and measure reactivation|
|Frequent returners|641|440|2.62|36,498|58%|Offer product guidance and track returns|
|Loyal spenders|2,212|161|8.38|160,629|12%|Test early access and track repeat margin|

## How to run locally

From the repository root in PowerShell with Python 3.11 and the existing virtual environment, launch the bundled demo.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run 07-intellimarket-ml/app/app.py
```

To retrain from Project 06 and refresh the bundle, use a second terminal at the repository root.

```powershell
Set-Location 07-intellimarket-ml
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$py = "..\.venv\Scripts\python.exe"
& $py -m src.train_regression
& $py -m src.train_classification
& $py -m src.train_clustering
& $py -m src.package_app
& $py -m pytest -q
& $py -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=300 notebooks/*.ipynb
```

The notebook command repeats training and refreshes the bundle. See [.env.example](.env.example) for variable names. The app checks Streamlit Secrets first and then the environment for GEMINI_API_KEY. Set the key in either location and optionally set GEMINI_MODEL in the environment. The default is `gemini-3.1-flash-lite` ([pricing](https://ai.google.dev/gemini-api/docs/pricing), [Python SDK](https://ai.google.dev/gemini-api/docs/text-generation)). The app sends summaries only on button clicks. Use simulated records with the free tier. Missing keys, empty answers and request failures use local templates.

### Deploy on Streamlit Community Cloud

1. Make sure the GitHub branch contains the complete `07-intellimarket-ml/app/` folder, including the three model files, metrics, charts and CSVs.
2. At [Community Cloud](https://share.streamlit.io/), select **Create app** and choose the existing GitHub app option.
3. Select `bhaveshvinodpatil20/data-analytics-ai-portfolio`, choose the branch containing these changes (`main` after merge), and enter `07-intellimarket-ml/app/app.py` as the main file.
4. In **Advanced settings**, select **Python 3.11**. Cloud uses the [requirements file beside the entry point](app/requirements.txt). For Gemini, add `GEMINI_API_KEY = "your-key"` in the Secrets field only. Leave it empty for offline mode.
5. Select **Deploy**. Open the app URL, check all six tabs and create a report. Confirm the badge shows the expected mode.

See the [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

```mermaid
flowchart LR
    G[GitHub] --> C[Streamlit Community Cloud] --> A[IntelliMarket app]
    S[Streamlit Secrets] -->|API key| M[Gemini]
    A -->|Request insights| M
    A -->|Missing key or API error| F[Offline templates]
```

### Run with Docker (optional)

From the repository root, build the app image and map Streamlit's default container port to a local port of your choice.

```powershell
docker build -t intellimarket 07-intellimarket-ml/app
docker run --rm -p 8502:8501 intellimarket
```

## Live Demo

[Open IntelliMarket AI on Streamlit](https://intellimarket-ml.streamlit.app/)

To run it locally, start Streamlit and open the URL printed in the terminal.

## Skills demonstrated

Time-based labeling, pandas aggregation, pipeline design, cross-validation, threshold selection, clustering, model interpretation, Streamlit, Docker packaging and automated tests.

## What I learned

A customer can place one order with several items. Counting lines would make that customer look more loyal. We also learned why the validation winner can differ from the test leader and why a high recall score still needs a campaign budget.

## Interview Questions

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

## Authors

Bhavesh Patil and Raj Patil
