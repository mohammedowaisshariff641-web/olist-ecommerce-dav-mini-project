"""Create a university-style DOCX report using actual pipeline outputs."""
import json
import sys
from pathlib import Path
ROOT_PATH = Path(__file__).resolve().parents[1]
if str(ROOT_PATH) not in sys.path:
    sys.path.insert(0, str(ROOT_PATH))
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from src.config import ROOT, REPORT_DIR

OUTPUT = ROOT / "reports" / "Olist_DAV_Mini_Project_Report.docx"

def add_heading(doc, text, level=1):
    doc.add_heading(text, level=level)

def add_metric_table(doc, metrics):
    table = doc.add_table(rows=1, cols=2)
    table.style = "Light Shading Accent 1"
    table.rows[0].cells[0].text = "Metric"
    table.rows[0].cells[1].text = "Computed value"
    for key, value in metrics.items():
        row = table.add_row().cells
        row[0].text = str(key).replace("_", " ").title()
        row[1].text = str(value)

def main():
    summary_path = REPORT_DIR / "analysis_summary.json"
    if not summary_path.exists():
        raise FileNotFoundError("Run python -m src.pipeline after placing Kaggle CSVs in data/raw/.")
    summary = json.loads(summary_path.read_text())
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(.7)
    section.bottom_margin = Inches(.7)
    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(11)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("THE NATIONAL INSTITUTE OF ENGINEERING, MYSURU")
    run.bold = True
    run.font.size = Pt(16)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("(Autonomous Institute under VTU, Belagavi)\n\n").bold = True
    p.add_run("DATA ANALYTICS AND VISUALIZATION (1BETC306)\n\n").bold = True
    p.add_run("E-COMMERCE SALES, CUSTOMER BEHAVIOUR\nAND SATISFACTION ANALYSIS").bold = True
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("\nA Mini Project Report\n\nSubmitted by\n").bold = True
    p.add_run("MOHAMMED OWAIS SHARIFF\nUSN: 4IK25CS112\n\n")
    p.add_run("Department of Computer Science and Engineering\nAcademic Year: [Update Academic Year]\nProject Guide: [Update Guide Name]")
    doc.add_page_break()

    add_heading(doc, "Abstract")
    k = summary["kpis"]
    doc.add_paragraph(
        "This project analyses the Brazilian E-Commerce Public Dataset by Olist, obtained from Kaggle. "
        "The work integrates related order, item, payment, review, customer and product tables to study "
        "sales performance, customer purchase behaviour, delivery operations and customer satisfaction. "
        "The implemented workflow includes data-quality diagnostics, descriptive statistics, exploratory "
        "visualization, correlation analysis, a Welch independent-samples t-test, RFM customer profiling, "
        "K-Means segmentation and a delivery-duration regression baseline. The following results are "
        "computed from the downloaded source data and are included to support reproducibility."
    )
    add_metric_table(doc, k)
    add_heading(doc, "Acknowledgement")
    doc.add_paragraph(
        "I express my sincere gratitude to the faculty members of the Department of Computer Science "
        "and Engineering, The National Institute of Engineering, Mysuru, for their guidance and support "
        "during this Data Analytics and Visualization mini-project."
    )
    add_heading(doc, "Table of Contents")
    for item in [
        "Chapter 1 — Introduction", "Chapter 2 — Tools and Technologies",
        "Chapter 3 — Data Preprocessing and Feature Engineering",
        "Chapter 4 — Exploratory Data Analysis",
        "Chapter 5 — Statistical and Correlation Analysis",
        "Chapter 6 — Predictive Analytics and Machine Learning",
        "Chapter 7 — Dashboard Design and Overview",
        "Chapter 8 — Results and Discussion", "Chapter 9 — Conclusion and Future Scope",
        "References"
    ]:
        doc.add_paragraph(item, style="List Number")

    add_heading(doc, "Chapter 1 — Introduction")
    doc.add_paragraph(
        "E-commerce platforms generate structured information about orders, products, payments, customers, "
        "sellers, delivery and reviews. Analysing these related tables together can reveal trends in sales, "
        "customer behaviour and service performance."
    )
    add_heading(doc, "Problem Statement", 2)
    doc.add_paragraph(
        "To analyse a multi-table e-commerce dataset and identify useful patterns in sales, product categories, "
        "customer purchasing behaviour, delivery performance and satisfaction using Python-based data analytics "
        "and visualization techniques."
    )
    add_heading(doc, "Objectives", 2)
    for item in [
        "Inspect the source tables and assess data quality.",
        "Perform data preprocessing and feature engineering.",
        "Explore sales, product, customer, delivery and review patterns.",
        "Apply statistical analysis and correlation techniques.",
        "Segment customers using RFM features and clustering.",
        "Evaluate a delivery-time prediction baseline.",
        "Present findings through an interactive Streamlit dashboard."
    ]:
        doc.add_paragraph(item, style="List Bullet")
    add_heading(doc, "Dataset Description", 2)
    doc.add_paragraph(
        "Source: Olist, Brazilian E-Commerce Public Dataset by Olist, Kaggle. "
        "Dataset page: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. "
        "The source consists of nine related CSV tables. Raw files are not redistributed in this report."
    )

    add_heading(doc, "Chapter 2 — Tools and Technologies")
    doc.add_paragraph(
        "Python is used for data processing and analysis. Pandas and NumPy support table operations and "
        "numerical computation. Matplotlib and Seaborn produce figures; SciPy supports statistical testing; "
        "scikit-learn provides clustering and regression; Streamlit and Plotly provide the interactive dashboard; "
        "GitHub manages project version history."
    )
    add_heading(doc, "Chapter 3 — Data Preprocessing and Feature Engineering")
    doc.add_paragraph(
        "The workflow loads the nine original Kaggle tables, reports missing values and duplicate full rows, "
        "and creates derived analytical features. Item, payment and review tables are aggregated to order level "
        "before joining to prevent row multiplication. Missing delivery timestamps are interpreted in relation "
        "to order status. IQR and Z-score methods are used as outlier diagnostics; flagged values are not "
        "automatically deleted."
    )
    quality = summary.get("table_quality", {})
    if quality:
        add_metric_table(doc, {name: f'{v.get("rows")} rows; {v.get("columns")} columns; {v.get("duplicate_full_rows")} duplicate rows'
                               for name, v in quality.items() if isinstance(v, dict)})
    add_heading(doc, "Chapter 4 — Exploratory Data Analysis")
    doc.add_paragraph(
        "The analysis includes descriptive statistics, monthly order and item-revenue trends, product-category "
        "performance, state-level summaries, delivery-duration distributions and review-score distributions. "
        "Item revenue is defined as the sum of item prices; freight and payment values are treated as separate measures."
    )
    figures = [
        ("monthly_revenue.png", "Figure 4.1: Monthly item revenue"),
        ("top_categories.png", "Figure 4.2: Top product categories"),
        ("review_scores.png", "Figure 4.3: Customer review scores"),
        ("delivery_duration.png", "Figure 4.4: Delivery duration distribution"),
        ("correlation_heatmap.png", "Figure 5.1: Correlation heatmap"),
        ("customer_segments.png", "Figure 6.1: RFM customer segments"),
    ]
    for filename, caption in figures[:4]:
        path = REPORT_DIR / "figures" / filename
        if path.exists():
            doc.add_picture(str(path), width=Inches(5.8))
            p = doc.add_paragraph(caption)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading(doc, "Chapter 5 — Statistical and Correlation Analysis")
    doc.add_paragraph(
        "Correlation analysis examines linear associations among numeric order-level features. A Welch "
        "independent-samples t-test compares review scores for late and on-time delivered orders. The test "
        "is observational and does not establish that delivery delay causes a change in satisfaction."
    )
    add_metric_table(doc, summary.get("delivery_review_welch_test", {}))
    corr_path = REPORT_DIR / "figures" / "correlation_heatmap.png"
    if corr_path.exists():
        doc.add_picture(str(corr_path), width=Inches(5.8))
        doc.add_paragraph("Figure 5.1: Correlation heatmap").alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading(doc, "Chapter 6 — Predictive Analytics and Machine Learning")
    doc.add_paragraph(
        "RFM features represent customer recency, purchase frequency and monetary value. Log-transformed "
        "features are standardized before K-Means clustering. A Random Forest regression baseline estimates "
        "delivery duration, while a Random Forest classifier predicts late versus on-time delivery. Both use "
        "purchase-time features only to reduce target leakage. Regression is evaluated using MAE, RMSE and "
        "R-squared; classification uses accuracy, precision, recall, F1-score and a confusion matrix. "
        "Cross-validation is also used to assess consistency."
    )
    add_metric_table(doc, {
        "RFM customer count": summary.get("customer_rfm_count"),
        "K-Means silhouette coefficient": summary.get("kmeans_silhouette"),
        **summary.get("delivery_time_regression", {}),
        **summary.get("late_delivery_classification", {})
    })
    segment_path = REPORT_DIR / "figures" / "customer_segments.png"
    if segment_path.exists():
        doc.add_picture(str(segment_path), width=Inches(5.8))
        doc.add_paragraph("Figure 6.1: RFM customer segments").alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading(doc, "Chapter 7 — Dashboard Design and Overview")
    doc.add_paragraph(
        "The Streamlit dashboard provides interactive filters for customer state, order status and purchase "
        "date. Tabs present sales trends, product and state comparisons, RFM customer segments, delivery and "
        "review analysis, and data-quality diagnostics. The dashboard is run locally using the documented command."
    )
    add_heading(doc, "Chapter 8 — Results and Discussion")
    add_metric_table(doc, k)
    doc.add_paragraph(
        "Interpret the computed measures with their definitions and scope. Revenue values are item-price sums "
        "and must not be described as net profit. Delivery and review relationships are associations, not causal effects."
    )
    add_heading(doc, "Chapter 9 — Conclusion and Future Scope")
    doc.add_paragraph(
        "The project demonstrates an end-to-end analytics workflow using a linked e-commerce dataset. "
        "Future extensions may include cohort-based retention, review-text sentiment analysis, demand forecasting "
        "and richer geographic analysis."
    )
    add_heading(doc, "References")
    doc.add_paragraph(
        "Olist. Brazilian E-Commerce Public Dataset by Olist. Kaggle. "
        "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce."
    )
    doc.add_paragraph("Course material: Data Analytics and Visualization, Modules 1–4, NIE Mysuru.")
    doc.add_paragraph(
        "Note: This report is generated from the analysis summary. Verify the academic year, project guide, "
        "and any institute-specific formatting requirements before submission."
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(f"Report created: {OUTPUT}")

if __name__ == "__main__":
    main()
