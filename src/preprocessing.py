"""Data-quality diagnostics and order/customer feature engineering."""
import numpy as np
import pandas as pd

def missingness_report(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "missing_count": df.isna().sum(),
        "missing_percent": (df.isna().mean() * 100).round(2),
        "dtype": df.dtypes.astype(str),
    }).sort_values("missing_percent", ascending=False)

def duplicate_report(df: pd.DataFrame) -> dict:
    return {"row_count": int(len(df)), "duplicate_rows": int(df.duplicated().sum())}

def iqr_outlier_report(series: pd.Series, multiplier: float = 1.5) -> dict:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return {"q1": np.nan, "q3": np.nan, "lower_bound": np.nan,
                "upper_bound": np.nan, "outlier_count": 0}
    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    low, high = q1 - multiplier * iqr, q3 + multiplier * iqr
    return {"q1": float(q1), "q3": float(q3), "lower_bound": float(low),
            "upper_bound": float(high),
            "outlier_count": int(((values < low) | (values > high)).sum())}

def zscore_outlier_count(series: pd.Series, threshold: float = 3.0) -> int:
    values = pd.to_numeric(series, errors="coerce").dropna()
    std = values.std(ddof=0)
    if not np.isfinite(std) or std == 0:
        return 0
    return int((((values - values.mean()) / std).abs() > threshold).sum())

def build_order_features(tables: dict) -> pd.DataFrame:
    """Create one row per order; aggregate child tables before joining."""
    orders = tables["orders"].copy()
    items = tables["items"].copy()
    payments = tables["payments"].copy()
    reviews = tables["reviews"].copy()
    customers = tables["customers"].copy()
    products = tables["products"].copy()
    translation = tables["category_translation"].copy()

    item_agg = items.groupby("order_id", as_index=False).agg(
        item_revenue=("price", "sum"),
        freight_value=("freight_value", "sum"),
        item_count=("order_item_id", "count"),
        unique_products=("product_id", "nunique"),
        unique_sellers=("seller_id", "nunique"),
    )
    pay_agg = payments.groupby("order_id", as_index=False).agg(
        payment_value=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
        payment_types=("payment_type", lambda s: ", ".join(sorted(set(s.dropna().astype(str))))),
    )
    review_agg = reviews.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean"),
        review_count=("review_id", "nunique"),
    )
    product_names = products[["product_id", "product_category_name"]].merge(
        translation, on="product_category_name", how="left"
    )
    item_categories = items[["order_id", "product_id"]].merge(
        product_names[["product_id", "product_category_name_english"]],
        on="product_id", how="left"
    )
    category_agg = item_categories.groupby("order_id", as_index=False).agg(
        categories=("product_category_name_english",
                    lambda s: ", ".join(sorted(set(s.dropna().astype(str))))[:500])
    )
    customer_cols = ["customer_id", "customer_unique_id", "customer_city", "customer_state"]
    result = (orders.merge(item_agg, on="order_id", how="left")
              .merge(pay_agg, on="order_id", how="left")
              .merge(review_agg, on="order_id", how="left")
              .merge(category_agg, on="order_id", how="left")
              .merge(customers[customer_cols], on="customer_id", how="left"))

    result["order_purchase_timestamp"] = pd.to_datetime(
        result["order_purchase_timestamp"], errors="coerce"
    )
    result["order_month"] = result["order_purchase_timestamp"].dt.to_period("M").astype(str)
    result["order_year"] = result["order_purchase_timestamp"].dt.year
    delivered_at = pd.to_datetime(result["order_delivered_customer_date"], errors="coerce")
    estimated_at = pd.to_datetime(result["order_estimated_delivery_date"], errors="coerce")
    result["delivery_days"] = (
        delivered_at - result["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    result["delivery_delay_days"] = (delivered_at - estimated_at).dt.total_seconds() / 86400
    result["is_delivered"] = result["order_status"].eq("delivered")
    result["is_late"] = result["delivery_delay_days"].gt(0).where(result["is_delivered"])
    return result

def customer_rfm(order_features: pd.DataFrame) -> pd.DataFrame:
    data = order_features.dropna(
        subset=["customer_unique_id", "order_purchase_timestamp"]
    ).copy()
    data = data[data["order_status"].eq("delivered")]
    if data.empty:
        return pd.DataFrame(columns=["customer_unique_id", "recency", "frequency", "monetary"])
    snapshot = data["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = data.groupby("customer_unique_id").agg(
        last_purchase=("order_purchase_timestamp", "max"),
        frequency=("order_id", "nunique"),
        monetary=("item_revenue", "sum"),
    )
    rfm["recency"] = (snapshot - rfm["last_purchase"]).dt.days
    return rfm.reset_index()[["customer_unique_id", "recency", "frequency", "monetary"]]
