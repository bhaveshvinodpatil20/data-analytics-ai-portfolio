# Smart Retail model card

Bhavesh Patil and Raj Patil • Snapshot 1 September 2025 • Seed 42

|Pipeline|Use|Validation|Limitation|
|---|---|---|---|
|Gradient boosting|Catalog MRP in INR|80 held-out products, MAE 2,947, R² 0.885|A pooled 90% error band covers 92.5% here. Cheap items need narrower category bands.|
|Random forest|120-day inactivity among previous buyers|907 held-out buyers, recall 93.1%, precision 71.6% at 0.40|215 false alerts. Assumes missing a churner costs twice a false alert.|
|KMeans|Campaign planning|4,532 customers, silhouette 0.271|Overlap is substantial. Cluster numbers depend on this fit.|

Only simulated Project 06 records were used. Membership and city tier are assumed static. Ratings are assumed available at delivery. Validate timestamp availability, probability calibration and error rates by tier on later cohorts before any live use. Monitor feature drift, return reporting delays and campaign margin. Avoid automatic price changes or exclusion from service. Only load trusted model files. Optional remote text uses summary statistics or three behavioural comparisons without customer IDs.
