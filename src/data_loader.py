"""Load and validate the original Kaggle Olist CSV tables."""
from pathlib import Path
import pandas as pd
from src.config import DATA_DIR, FILES

class DatasetError(FileNotFoundError):
    """Raised when the original Kaggle CSV files are not present."""

def dataset_status(data_dir: Path = DATA_DIR) -> dict:
    return {key: (data_dir / filename).exists() for key, filename in FILES.items()}

def load_tables(data_dir: Path = DATA_DIR) -> dict:
    status = dataset_status(data_dir)
    missing = [FILES[key] for key, exists in status.items() if not exists]
    if missing:
        raise DatasetError(
            f"Missing Kaggle CSV files in {data_dir}: {', '.join(missing)}. "
            "Follow DATASET.md to download the official Kaggle dataset."
        )
    tables = {key: pd.read_csv(data_dir / filename) for key, filename in FILES.items()}
    date_columns = {
        "orders": ["order_purchase_timestamp", "order_approved_at",
                   "order_delivered_carrier_date", "order_delivered_customer_date",
                   "order_estimated_delivery_date"],
        "reviews": ["review_creation_date", "review_answer_timestamp"],
    }
    for table_name, columns in date_columns.items():
        for column in columns:
            if column in tables[table_name]:
                tables[table_name][column] = pd.to_datetime(
                    tables[table_name][column], errors="coerce"
                )
    return tables
