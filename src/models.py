"""Customer clustering and delivery-time regression experiments."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, silhouette_score, accuracy_score, precision_score, recall_score, f1_score, confusion_matrix)

RFM_FEATURES = ["recency", "frequency", "monetary"]

def segment_customers(rfm: pd.DataFrame, n_clusters: int = 4, random_state: int = 42):
    if len(rfm) < max(3, n_clusters):
        raise ValueError("Insufficient customer records for clustering.")
    features = np.log1p(rfm[RFM_FEATURES].clip(lower=0))
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)),
    ])
    labels = model.fit_predict(features)
    output = rfm.copy()
    output["cluster"] = labels
    scaled = model.named_steps["scaler"].transform(features)
    score = silhouette_score(scaled, labels) if len(set(labels)) > 1 else np.nan
    return output, model, float(score)

def hierarchical_customer_clusters(rfm: pd.DataFrame, n_clusters: int = 4):
    if len(rfm) < max(3, n_clusters):
        raise ValueError("Insufficient customer records for hierarchical clustering.")
    features = StandardScaler().fit_transform(np.log1p(rfm[RFM_FEATURES].clip(lower=0)))
    return AgglomerativeClustering(n_clusters=n_clusters).fit_predict(features)

def predict_delivery_time(order_features: pd.DataFrame) -> dict:
    """Random-forest baseline using purchase-time features only (no target leakage)."""
    data = order_features.copy()
    data["purchase_hour"] = data["order_purchase_timestamp"].dt.hour
    data["purchase_month"] = data["order_purchase_timestamp"].dt.month
    data["purchase_weekday"] = data["order_purchase_timestamp"].dt.dayofweek
    feature_cols = ["item_count", "freight_value", "payment_value",
                    "purchase_hour", "purchase_month", "purchase_weekday"]
    data = data[data["is_delivered"] & data["delivery_days"].between(0, 120)]
    data = data.dropna(subset=feature_cols + ["delivery_days"])
    if len(data) < 100:
        raise ValueError("Not enough complete delivered orders for the regression experiment.")
    X, y = data[feature_cols], data["delivery_days"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.2, random_state=42
    )
    model = RandomForestRegressor(
        n_estimators=120, random_state=42, n_jobs=-1, min_samples_leaf=3
    )
    model.fit(X_train, y_train)
    predicted = model.predict(X_test)
    cv = cross_val_score(model, X, y, cv=5, scoring="neg_mean_absolute_error", n_jobs=-1)
    return {
        "model": model, "feature_names": feature_cols,
        "mae_days": float(mean_absolute_error(y_test, predicted)),
        "rmse_days": float(np.sqrt(mean_squared_error(y_test, predicted))),
        "r2": float(r2_score(y_test, predicted)),
        "cv_mae_mean_days": float(-cv.mean()), "cv_mae_std_days": float(cv.std()),
        "test_size": int(len(y_test)),
    }


def predict_late_delivery(order_features: pd.DataFrame) -> dict:
    """Binary classification of late delivery using only purchase-time attributes."""
    data = order_features.copy()
    data["purchase_hour"] = data["order_purchase_timestamp"].dt.hour
    data["purchase_month"] = data["order_purchase_timestamp"].dt.month
    data["purchase_weekday"] = data["order_purchase_timestamp"].dt.dayofweek
    feature_cols = ["item_count", "freight_value", "payment_value",
                    "purchase_hour", "purchase_month", "purchase_weekday"]
    data = data[data["is_delivered"] & data["is_late"].notna()]
    data = data.dropna(subset=feature_cols + ["is_late"])
    y = data["is_late"].astype(int)
    if len(data) < 100 or y.nunique() < 2 or y.value_counts().min() < 2:
        raise ValueError("Not enough examples from both delivery classes for classification.")
    X = data[feature_cols]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=120, random_state=42, n_jobs=-1,
        min_samples_leaf=3, class_weight="balanced"
    )
    model.fit(X_train, y_train)
    predicted = model.predict(X_test)
    cv_f1 = cross_val_score(model, X, y, cv=5, scoring="f1", n_jobs=-1)
    return {
        "model": model, "feature_names": feature_cols,
        "accuracy": float(accuracy_score(y_test, predicted)),
        "precision_late": float(precision_score(y_test, predicted, zero_division=0)),
        "recall_late": float(recall_score(y_test, predicted, zero_division=0)),
        "f1_late": float(f1_score(y_test, predicted, zero_division=0)),
        "cv_f1_mean": float(cv_f1.mean()), "cv_f1_std": float(cv_f1.std()),
        "confusion_matrix": confusion_matrix(y_test, predicted).tolist(),
        "test_size": int(len(y_test)),
    }
