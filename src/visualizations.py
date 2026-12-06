"""Generate reproducible figures for the report from computed data."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from src.analytics import monthly_trend, category_performance, correlation_matrix

def generate_figures(tables, orders, segments, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    trend = monthly_trend(orders)
    if not trend.empty:
        fig, ax = plt.subplots(figsize=(11, 5))
        sns.lineplot(data=trend, x="order_month", y="item_revenue_brl", marker="o", ax=ax)
        ax.set(title="Monthly Item Revenue", xlabel="Purchase month", ylabel="Item revenue (BRL)")
        ax.tick_params(axis="x", rotation=55)
        fig.tight_layout()
        fig.savefig(output_dir / "monthly_revenue.png", dpi=160)
        plt.close(fig)

    categories = category_performance(tables, 12)
    if not categories.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.barplot(data=categories.sort_values("item_revenue_brl"),
                    x="item_revenue_brl", y="product_category_name_english", ax=ax)
        ax.set(title="Top Product Categories by Item Revenue",
               xlabel="Item revenue (BRL)", ylabel="Category")
        fig.tight_layout()
        fig.savefig(output_dir / "top_categories.png", dpi=160)
        plt.close(fig)

    review = orders["review_score"].dropna()
    if not review.empty:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.countplot(x=review.astype(int), ax=ax)
        ax.set(title="Customer Review Score Distribution", xlabel="Review score", ylabel="Orders")
        fig.tight_layout()
        fig.savefig(output_dir / "review_scores.png", dpi=160)
        plt.close(fig)

    delivery = orders.loc[orders["is_delivered"], "delivery_days"].dropna()
    if not delivery.empty:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.histplot(delivery.clip(upper=delivery.quantile(.99)), bins=35, kde=True, ax=ax)
        ax.set(title="Delivery Duration Distribution (99th percentile capped for display)",
               xlabel="Delivery duration (days)", ylabel="Orders")
        fig.tight_layout()
        fig.savefig(output_dir / "delivery_duration.png", dpi=160)
        plt.close(fig)

    corr = correlation_matrix(orders)
    if not corr.empty:
        fig, ax = plt.subplots(figsize=(9, 7))
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
        ax.set_title("Correlation Matrix of Numeric Order Features")
        fig.tight_layout()
        fig.savefig(output_dir / "correlation_heatmap.png", dpi=160)
        plt.close(fig)

    if not segments.empty:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.scatterplot(data=segments, x="frequency", y="monetary",
                        hue="cluster", alpha=.65, ax=ax)
        ax.set_yscale("log")
        ax.set(title="RFM Customer Segments", xlabel="Purchase frequency",
               ylabel="Monetary value (BRL, log scale)")
        fig.tight_layout()
        fig.savefig(output_dir / "customer_segments.png", dpi=160)
        plt.close(fig)
