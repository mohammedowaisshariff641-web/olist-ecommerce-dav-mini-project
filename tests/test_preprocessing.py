import pandas as pd
from src.preprocessing import missingness_report, duplicate_report, iqr_outlier_report

def test_missingness_report_counts_nulls():
    report = missingness_report(pd.DataFrame({"x": [1, None], "y": ["a", "b"]}))
    assert report.loc["x", "missing_count"] == 1
    assert report.loc["y", "missing_count"] == 0

def test_duplicate_report_counts_full_duplicate_rows():
    assert duplicate_report(pd.DataFrame({"x": [1, 1, 2]}))["duplicate_rows"] == 1

def test_iqr_report_detects_extreme_value():
    report = iqr_outlier_report(pd.Series([1, 2, 3, 4, 5, 6, 100]))
    assert report["outlier_count"] >= 1
