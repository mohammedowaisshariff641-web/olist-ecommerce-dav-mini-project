"""Descriptive, time-series, correlation and hypothesis-test analytics."""
import numpy as np
import pandas as pd
from scipy import stats

def descriptive_summary(series: pd.Series) -> dict:
    x = pd.to_numeric(series, errors="coerce").dropna()
    if x.empty:
        return {}
    return {
        "count": int(x.count()), "mean": float(x.mean()), "median": float(x.median()),
        "mode": float(x.mode().iloc[0]), "variance": float(x.var()),
        "standard_deviation": float(x.std()), "min": float(x.min()),
        "q1": float(x.quantile(.25)), "q3": float(x.quantile(.75)),
        "p90": float(x.quantile(.90)), "max": float(x.max()),
        "skewness": float(x.skew()), "kurtosis": float(x.kurt()),
    }

def kpi_summary(orders: pd.DataFrame) -> dict:
    delivered = orders[orders["order_status"].eq("delivered")]
    return {
        "orders": int(orders["order_id"].nunique()),
        "delivered_orders": int(delivered["order_id"].nunique()),
        "item_revenue_brl": float(orders["item_revenue"].sum()),
        "freight_brl": float(orders["freight_value"].sum()),
        "payment_value_brl": float(orders["payment_value"].sum()),
        "average_payment_per_delivered_order_brl":
            float(delivered.groupby("order_id")["payment_value"].first().mean())
            if len(delivered) else np.nan,
        "average_review_score": float(orders["review_score"].mean()),
        "late_delivery_rate_pct": float(delivered["is_late"].mean() * 100),
    }

def monthly_trend(orders: pd.DataFrame) -> pd.DataFrame:
    data = orders.dropna(subset=["order_purchase_timestamp"])
    return data.groupby("order_month", as_index=False).agg(
        orders=("order_id", "nunique"),
        item_revenue_brl=("item_revenue", "sum"),
        payment_value_brl=("payment_value", "sum"),
    ).sort_values("order_month")

def category_performance(tables: dict, top_n: int = 15) -> pd.DataFrame:
    data = tables["items"].merge(tables["products"], on="product_id", how="left")
    data = data.merge(tables["category_translation"], on="product_category_name", how="left")
    label = "product_category_name_english"
    if label not in data:
        label = "product_category_name"
    return (data.groupby(label, dropna=False).agg(
        item_revenue_brl=("price", "sum"),
        units_sold=("order_item_id", "count"),
        average_item_price_brl=("price", "mean"),
    ).reset_index().sort_values("item_revenue_brl", ascending=False).head(top_n))

def state_performance(orders: pd.DataFrame) -> pd.DataFrame:
    return (orders.groupby("customer_state", as_index=False).agg(
        orders=("order_id", "nunique"), item_revenue_brl=("item_revenue", "sum"),
        average_review=("review_score", "mean")
    ).sort_values("item_revenue_brl", ascending=False))

def correlation_matrix(orders: pd.DataFrame) -> pd.DataFrame:
    columns = ["item_revenue", "freight_value", "payment_value", "item_count",
               "unique_products", "delivery_days", "delivery_delay_days", "review_score",
               "payment_installments"]
    return orders[[c for c in columns if c in orders]].corr(numeric_only=True)

def delivery_review_test(orders: pd.DataFrame) -> dict:
    """Welch t-test: mean review score for late vs on-time delivered orders."""
    data = orders.loc[orders["is_delivered"] & orders["is_late"].notna()].copy()
    # is_late is nullable after feature engineering; convert only the filtered
    # non-null values to bool before applying boolean masks (pandas 3 safe).
    late_mask = data["is_late"].astype(bool)
    on_time = data.loc[~late_mask, "review_score"].dropna()
    late = data.loc[late_mask, "review_score"].dropna()
    if len(on_time) < 2 or len(late) < 2:
        return {"n_on_time": len(on_time), "n_late": len(late),
                "t_statistic": np.nan, "p_value": np.nan}
    test = stats.ttest_ind(late, on_time, equal_var=False, nan_policy="omit")
    return {"n_on_time": len(on_time), "n_late": len(late),
            "mean_on_time": float(on_time.mean()), "mean_late": float(late.mean()),
            "t_statistic": float(test.statistic), "p_value": float(test.pvalue)}
