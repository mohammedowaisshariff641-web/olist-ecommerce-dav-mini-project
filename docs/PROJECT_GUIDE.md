# Project methodology and guide

## Research questions
1. How do monthly order volume and item revenue change over time?
2. Which product categories contribute most to item revenue and units sold?
3. How do sales and customer satisfaction differ across Brazilian states?
4. What patterns appear in delivery duration, delivery delay and review scores?
5. Is delivery lateness associated with review scores?
6. Can customer RFM profiles be grouped into interpretable segments?
7. Can purchase-time attributes estimate delivery duration?

## DAV syllabus mapping
- Module 1: data analytics lifecycle, structured data, Python, NumPy, Pandas, data loading, inspection, filtering and aggregation.
- Module 2: mean, median, mode, variance, standard deviation, percentiles, skewness, kurtosis, correlation/covariance, hypothesis-testing basics, histograms, box plots, scatter plots, heatmaps and univariate/bivariate/multivariate EDA.
- Module 3: missing values, duplicates, inconsistencies, imputation decisions, IQR/Z-score outlier diagnostics, Pandas merge/join/group/pivot operations, normalization, standardization, categorical encoding, feature selection and optional PCA.
- Module 4: predictive analytics, machine-learning lifecycle, regression, clustering, train/test split, cross-validation and model evaluation.

## Measurement definitions
- Orders: distinct order identifiers.
- Item revenue: sum of order-item price. Freight is separate.
- Payment value: sum of payment records per order; not substituted for item revenue.
- Delivery duration: delivered timestamp minus purchase timestamp, in days.
- Delivery delay: actual delivered timestamp minus estimated delivery timestamp; positive means late.
- Review score: mean score per order if multiple reviews exist.
- RFM frequency: distinct delivered orders per unique customer.
- RFM monetary: sum of item prices for delivered orders per unique customer.
- RFM recency: days between latest purchase in the dataset and each customer's latest delivered purchase.

## Preprocessing decisions
- Preserve original CSVs unchanged.
- Aggregate item, payment and review child tables to order grain before joining, preventing row multiplication.
- Missing timestamps are interpreted with order status; undelivered orders may legitimately lack delivery dates.
- Report missingness and duplicates before deciding whether to remove or impute.
- Use IQR and Z-score to flag extreme item prices; do not automatically delete valid high-value transactions.
- RFM includes delivered orders with a known customer_unique_id.
- Standardize log-transformed RFM features before K-Means.
- Delivery regression uses only variables available at purchase time; actual delivery timestamps are excluded from predictors to prevent target leakage.
- Welch's t-test compares review scores for late and on-time delivered orders. It cannot establish causation.

## Model evaluation
Report test-set MAE, RMSE and R-squared for delivery-time regression alongside cross-validation MAE. For segmentation, report silhouette coefficient and cluster profiles. Cluster IDs are arbitrary labels, not a customer ranking.

## Limitations
The dataset is a historical view of one Brazilian marketplace, not a current market census. Customer IDs are pseudonymous. Reviews may be missing. Delivery duration is modelled only for completed deliveries, and observational associations do not prove causal relationships.
