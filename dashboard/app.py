"""Interactive Streamlit dashboard for the Olist Kaggle dataset."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_loader import load_tables, DatasetError
from src.preprocessing import build_order_features, customer_rfm
from src.analytics import kpi_summary, monthly_trend, category_performance, correlation_matrix
from src.models import segment_customers, predict_delivery_time, predict_late_delivery

st.set_page_config(page_title="Olist | E-Commerce Intelligence", page_icon="🛍️", layout="wide")
# Consistent visual system for the project presentation.
_css = Path(__file__).with_name("style.css")
if _css.exists():
    st.markdown(f"<style>{_css.read_text()}</style>", unsafe_allow_html=True)
st.markdown("""
<div class="olist-hero">
  <div class="olist-eyebrow">DAV mini-project · Brazilian E-Commerce</div>
  <h1>Olist E-Commerce Intelligence</h1>
  <p>Explore sales performance, customer behaviour, product demand and delivery experience in one place.</p>
</div>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading and preparing Kaggle data…")
def prepare_data():
    source_tables = load_tables()
    return source_tables, build_order_features(source_tables)

try:
    tables, orders = prepare_data()
except (DatasetError, FileNotFoundError) as error:
    st.error("Kaggle dataset files are not present yet.")
    st.write(str(error))
    st.markdown("Follow DATASET.md to download the original CSV files from Kaggle into data/raw/.")
    st.link_button("Open Olist on Kaggle", "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
    st.stop()

st.sidebar.header("Explore the data")
states = sorted(orders["customer_state"].dropna().unique().tolist())
statuses = sorted(orders["order_status"].dropna().unique().tolist())
chosen_states = st.sidebar.multiselect("Customer state", states, default=states)
chosen_status = st.sidebar.multiselect("Order status", statuses, default=statuses)
date_min = orders["order_purchase_timestamp"].min().date()
date_max = orders["order_purchase_timestamp"].max().date()
chosen_dates = st.sidebar.date_input("Purchase date range", value=(date_min, date_max),
                                     min_value=date_min, max_value=date_max)
filtered = orders[orders["customer_state"].isin(chosen_states) &
                  orders["order_status"].isin(chosen_status)].copy()
if isinstance(chosen_dates, (tuple, list)) and len(chosen_dates) == 2:
    filtered = filtered[filtered["order_purchase_timestamp"].dt.date.between(*chosen_dates)]

metrics = kpi_summary(filtered)
st.subheader("Business overview")
a, b, c, d, e = st.columns(5)
a.metric("Orders", f'{metrics["orders"]:,}')
b.metric("Delivered", f'{metrics["delivered_orders"]:,}')
c.metric("Item revenue", f'R$ {metrics["item_revenue_brl"]:,.0f}')
d.metric("Average review", f'{metrics["average_review_score"]:.2f}' if pd.notna(metrics["average_review_score"]) else "N/A")
e.metric("Late delivery", f'{metrics["late_delivery_rate_pct"]:.1f}%' if pd.notna(metrics["late_delivery_rate_pct"]) else "N/A")
st.caption("Item revenue is the sum of order-item prices. Freight and payment totals are separate measures.")

sales_tab, product_tab, customer_tab, delivery_tab, quality_tab = st.tabs(
    ["Sales trends", "Products & states", "Customer segments", "Delivery & reviews", "Data quality"]
)
with sales_tab:
    trend = monthly_trend(filtered)
    if trend.empty:
        st.info("No records match the selected filters.")
    else:
        x, y = st.columns(2)
        x.plotly_chart(px.line(trend, x="order_month", y="item_revenue_brl", markers=True,
                               title="Monthly item revenue (BRL)"), use_container_width=True)
        y.plotly_chart(px.bar(trend, x="order_month", y="orders", title="Orders by month"),
                       use_container_width=True)
    status_counts = filtered["order_status"].value_counts().rename_axis("status").reset_index(name="orders")
    st.plotly_chart(px.pie(status_counts, names="status", values="orders", hole=.5,
                           title="Order status distribution"), use_container_width=True)

with product_tab:
    categories = category_performance(tables, 15)
    label = "product_category_name_english"
    left, right = st.columns(2)
    left.plotly_chart(px.bar(categories.sort_values("item_revenue_brl"), x="item_revenue_brl",
                             y=label, orientation="h", title="Top categories by item revenue"),
                      use_container_width=True)
    states_data = filtered.groupby("customer_state", as_index=False).agg(
        orders=("order_id", "nunique"), item_revenue_brl=("item_revenue", "sum"))
    right.plotly_chart(px.bar(states_data.sort_values("item_revenue_brl", ascending=False),
                              x="customer_state", y="item_revenue_brl",
                              title="Item revenue by customer state"), use_container_width=True)
    st.dataframe(categories, use_container_width=True)

with customer_tab:
    rfm = customer_rfm(filtered)
    if len(rfm) >= 4:
        segments, _, silhouette = segment_customers(rfm)
        st.caption(f"K-Means silhouette coefficient: {silhouette:.3f}")
        st.plotly_chart(px.scatter(segments, x="frequency", y="monetary",
                                   color=segments["cluster"].astype(str),
                                   hover_data=["recency"], log_y=True,
                                   title="RFM customer segments"), use_container_width=True)
        profile = segments.groupby("cluster", as_index=False).agg(
            customers=("customer_unique_id", "count"),
            average_recency_days=("recency", "mean"),
            average_orders=("frequency", "mean"),
            average_spend_brl=("monetary", "mean"))
        st.dataframe(profile.round(2), use_container_width=True)
    else:
        st.info("Not enough customers in the current filters for clustering.")

with delivery_tab:
    delivered = filtered[filtered["is_delivered"]]
    left, right = st.columns(2)
    left.plotly_chart(px.histogram(delivered.dropna(subset=["delivery_days"]),
                                   x="delivery_days", nbins=40, title="Delivery duration (days)"),
                      use_container_width=True)
    right.plotly_chart(px.histogram(filtered.dropna(subset=["review_score"]),
                                    x="review_score", nbins=5, title="Review score distribution"),
                       use_container_width=True)
    late = delivered.groupby("is_late", dropna=True).agg(
        orders=("order_id", "nunique"), average_review=("review_score", "mean")).reset_index()
    if not late.empty:
        late["delivery_group"] = late["is_late"].map({True: "Late", False: "On time"})
        st.plotly_chart(px.bar(late, x="delivery_group", y="average_review",
                               title="Average review by delivery status"), use_container_width=True)
    st.subheader("Machine-learning evaluation (Module 4)")
    if st.button("Evaluate delivery prediction models"):
        with st.spinner("Training and validating models…"):
            try:
                clf = predict_late_delivery(filtered)
                st.markdown("**Late-delivery classification**")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Accuracy", f'{clf["accuracy"]:.3f}')
                c2.metric("Precision", f'{clf["precision_late"]:.3f}')
                c3.metric("Recall", f'{clf["recall_late"]:.3f}')
                c4.metric("F1-score", f'{clf["f1_late"]:.3f}')
                st.write("Confusion matrix (actual rows × predicted columns):")
                st.dataframe(pd.DataFrame(clf["confusion_matrix"], index=["On time", "Late"], columns=["Predicted on time", "Predicted late"]))
            except ValueError as exc:
                st.warning(str(exc))
            try:
                reg = predict_delivery_time(filtered)
                st.markdown("**Delivery-duration regression**")
                r1, r2, r3 = st.columns(3)
                r1.metric("MAE (days)", f'{reg["mae_days"]:.2f}')
                r2.metric("RMSE (days)", f'{reg["rmse_days"]:.2f}')
                r3.metric("R²", f'{reg["r2"]:.3f}')
            except ValueError as exc:
                st.warning(str(exc))

with quality_tab:
    quality = [{"table": name, "rows": len(frame), "columns": len(frame.columns),
                "missing_cells": int(frame.isna().sum().sum()),
                "duplicate_full_rows": int(frame.duplicated().sum())}
               for name, frame in tables.items()]
    st.dataframe(pd.DataFrame(quality), use_container_width=True)
    corr = correlation_matrix(filtered)
    if not corr.empty:
        st.plotly_chart(px.imshow(corr, text_auto=".2f", aspect="auto",
                                  title="Correlation matrix of numeric order features"),
                        use_container_width=True)
    st.info("Missing delivery timestamps can be expected for orders not yet delivered. Missingness is interpreted in context.")
st.caption("Source: Olist Brazilian E-Commerce Public Dataset, Kaggle. All values respond to the selected filters.")
