"""Project paths and expected Kaggle Olist files."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("OLIST_DATA_DIR", str(ROOT / "data" / "raw")))
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "generated"
MODEL_DIR = ROOT / "models"

FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

def ensure_output_dirs():
    for path in (PROCESSED_DIR, REPORT_DIR, MODEL_DIR):
        path.mkdir(parents=True, exist_ok=True)
