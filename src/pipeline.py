"""Run the full reproducible analytics pipeline after Kaggle data is downloaded."""
import json
from src.config import ensure_output_dirs, PROCESSED_DIR, REPORT_DIR
from src.data_loader import load_tables
from src.preprocessing import (
    build_order_features, customer_rfm, missingness_report,
    duplicate_report, iqr_outlier_report, zscore_outlier_count,
)
from src.analytics import (
    kpi_summary, monthly_trend, category_performance, state_performance,
    correlation_matrix, delivery_review_test, descriptive_summary,
)
from src.models import segment_customers, predict_delivery_time, predict_late_delivery
from src.visualizations import generate_figures

def main():
    ensure_output_dirs()
    tables = load_tables()
    orders = build_order_features(tables)
    rfm = customer_rfm(orders)
    segments, _, silhouette = segment_customers(rfm)

    quality = {}
    for name, frame in tables.items():
        missingness_report(frame).to_csv(REPORT_DIR / f"{name}_missingness.csv")
        quality[name] = {
            "rows": int(len(frame)),
            "columns": int(len(frame.columns)),
            "duplicate_full_rows": duplicate_report(frame)["duplicate_rows"],
        }
    quality["items_price_iqr"] = iqr_outlier_report(tables["items"]["price"])
    quality["items_price_zscore_outliers"] = zscore_outlier_count(tables["items"]["price"])

    monthly_trend(orders).to_csv(PROCESSED_DIR / "monthly_trend.csv", index=False)
    category_performance(tables, 20).to_csv(PROCESSED_DIR / "category_performance.csv", index=False)
    state_performance(orders).to_csv(PROCESSED_DIR / "state_performance.csv", index=False)
    correlation_matrix(orders).to_csv(REPORT_DIR / "correlation_matrix.csv")
    rfm.to_csv(PROCESSED_DIR / "customer_rfm.csv", index=False)
    segments.to_csv(PROCESSED_DIR / "customer_segments.csv", index=False)
    orders.to_parquet(PROCESSED_DIR / "order_features.parquet", index=False)
    generate_figures(tables, orders, segments, REPORT_DIR / "figures")

    review_test = delivery_review_test(orders)
    try:
        classification = predict_late_delivery(orders)
        classification.pop("model", None)
        classification.pop("feature_names", None)
    except ValueError as exc:
        classification = {"not_run_reason": str(exc)}
    try:
        regression = predict_delivery_time(orders)
        regression.pop("model", None)
        regression.pop("feature_names", None)
    except ValueError as exc:
        regression = {"not_run_reason": str(exc)}

    summary = {
        "source": "Kaggle: Olist Brazilian E-Commerce Public Dataset",
        "table_quality": quality,
        "kpis": kpi_summary(orders),
        "descriptive_item_revenue": descriptive_summary(orders["item_revenue"]),
        "customer_rfm_count": int(len(rfm)),
        "kmeans_silhouette": silhouette,
        "delivery_review_welch_test": review_test,
        "delivery_time_regression": regression,
        "late_delivery_classification": classification,
        "interpretation_note": "Statistical association is not proof of causation.",
    }
    (REPORT_DIR / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2, default=str)
    )
    print(json.dumps(summary, indent=2, default=str))

if __name__ == "__main__":
    main()
