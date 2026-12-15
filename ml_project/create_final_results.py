
import os
import json
import pandas as pd

from openpyxl import load_workbook
from openpyxl.styles import (
    Font, PatternFill, Border, Side, Alignment
)
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_DIR = os.path.join(BASE_DIR, "reports")

JSON_PATH = os.path.join(REPORT_DIR, "url_model_test_results.json")
VALIDATION_PATH = os.path.join(REPORT_DIR, "url_model_validation.csv")
AUDIT_PATH = os.path.join(REPORT_DIR, "url_detection_audit.csv")
SPLIT_PATH = os.path.join(REPORT_DIR, "domain_split_summary.csv")

OUTPUT_PATH = os.path.join(
    REPORT_DIR, "PhishGuard_AI_Final_Results.xlsx"
)

# --------------------------------------------------
# CHECK REQUIRED FILES
# --------------------------------------------------

required_files = [JSON_PATH, VALIDATION_PATH]

for path in required_files:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file missing: {path}")

with open(JSON_PATH, "r", encoding="utf-8") as file:
    test = json.load(file)

validation = pd.read_csv(VALIDATION_PATH)

# --------------------------------------------------
# TEST PERFORMANCE
# --------------------------------------------------

metric_keys = [
    ("Selected Model", "Selected_Model"),
    ("Accuracy", "Accuracy"),
    ("Phishing Precision", "Phishing_Precision"),
    ("Phishing Recall", "Phishing_Recall"),
    ("Phishing F1-Score", "Phishing_F1"),
    ("ROC-AUC", "ROC_AUC"),
    ("True Positives", "True_Positives"),
    ("False Negatives", "False_Negatives"),
    ("False Positives", "False_Positives"),
    ("True Negatives", "True_Negatives"),
]

test_table = pd.DataFrame([
    [label, test.get(key, "Not available")]
    for label, key in metric_keys
], columns=["Performance Metric", "Result"])

# --------------------------------------------------
# CONFUSION MATRIX
# Rows = Actual, Columns = Predicted
# Positive class = Phishing
# --------------------------------------------------

tp = int(test["True_Positives"])
fn = int(test["False_Negatives"])
fp = int(test["False_Positives"])
tn = int(test["True_Negatives"])

confusion = pd.DataFrame(
    [
        [tp, fn],
        [fp, tn]
    ],
    index=["Actual Phishing", "Actual Legitimate"],
    columns=["Predicted Phishing", "Predicted Legitimate"]
)

# --------------------------------------------------
# PROJECT DETAILS
# --------------------------------------------------

details = [
    ["Project Name", "Phishing Detection System - PhishGuard AI"],
    ["Dataset", "PhiUSIIL Phishing URL Dataset"],
    ["Selected Model", test.get("Selected_Model", "Not available")],
    ["Positive Class", "Phishing"],
    ["Label Mapping", "0 = Phishing, 1 = Legitimate"],
    ["Data Splitting", "Domain-wise Train / Validation / Test"],
    ["Domain Leakage", "No domain overlap between splits (as audited)"],
    ["Evaluation", "Held-out test dataset"],
    ["Model Retraining", "Not performed during report generation"],
    ["Interpretation", "Metrics describe performance on this dataset; real-world performance may differ."]
]

details_df = pd.DataFrame(
    details, columns=["Project Information", "Description"]
)

# --------------------------------------------------
# OPTIONAL REPORT DATA
# --------------------------------------------------

audit = (
    pd.read_csv(AUDIT_PATH)
    if os.path.exists(AUDIT_PATH)
    else None
)

split = (
    pd.read_csv(SPLIT_PATH)
    if os.path.exists(SPLIT_PATH)
    else None
)

# --------------------------------------------------
# CREATE WORKBOOK
# --------------------------------------------------

with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:

    # Summary sheet
    test_table.to_excel(
        writer, sheet_name="Results Summary", index=False,
        startrow=4
    )

    # Other sheets
    test_table.to_excel(
        writer, sheet_name="Test Performance", index=False
    )

    validation.to_excel(
        writer, sheet_name="Validation Comparison", index=False
    )

    confusion.to_excel(
        writer, sheet_name="Confusion Matrix"
    )

    details_df.to_excel(
        writer, sheet_name="Project Details", index=False
    )

    if audit is not None:
        audit.to_excel(
            writer, sheet_name="Prediction Audit", index=False
        )

    if split is not None:
        split.to_excel(
            writer, sheet_name="Domain Split Summary", index=False
        )

# --------------------------------------------------
# PROFESSIONAL FORMATTING
# --------------------------------------------------

wb = load_workbook(OUTPUT_PATH)

navy = "172554"
blue = "2563EB"
cyan = "06B6D4"
light_blue = "DBEAFE"
white = "FFFFFF"
dark = "172033"
green = "DCFCE7"

thin_border = Border(
    left=Side(style="thin", color="D5DEEA"),
    right=Side(style="thin", color="D5DEEA"),
    top=Side(style="thin", color="D5DEEA"),
    bottom=Side(style="thin", color="D5DEEA")
)

for ws in wb.worksheets:

    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.orientation = "landscape"

    # Header styling
    header_row = 5 if ws.title == "Results Summary" else 1

    for cell in ws[header_row]:
        cell.fill = PatternFill("solid", fgColor=navy)
        cell.font = Font(
            name="Aptos", bold=True, color=white, size=11
        )
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
        cell.border = thin_border

    ws.row_dimensions[header_row].height = 30

    # Body styling
    for row in ws.iter_rows(
        min_row=header_row + 1,
        max_row=ws.max_row
    ):
        for cell in row:
            cell.font = Font(name="Aptos", size=10, color=dark)
            cell.alignment = Alignment(
                vertical="center", wrap_text=True
            )
            cell.border = thin_border

            if cell.row % 2 == 0:
                cell.fill = PatternFill(
                    "solid", fgColor="F1F5F9"
                )

    # Automatic widths with sensible limits
    for column in ws.columns:
        letter = get_column_letter(column[0].column)
        max_length = 0

        for cell in column:
            if cell.value is not None:
                max_length = max(
                    max_length, len(str(cell.value))
                )

        ws.column_dimensions[letter].width = min(
            max(max_length + 3, 16), 42
        )

    ws.auto_filter.ref = (
        f"A{header_row}:{get_column_letter(ws.max_column)}{ws.max_row}"
    )

# --------------------------------------------------
# RESULTS SUMMARY DESIGN
# --------------------------------------------------

ws = wb["Results Summary"]

ws.merge_cells("A1:B1")
ws["A1"] = "PHISHGUARD AI | FINAL MODEL RESULTS"
ws["A1"].font = Font(
    name="Aptos Display", size=18, bold=True, color=white
)
ws["A1"].fill = PatternFill("solid", fgColor=navy)
ws["A1"].alignment = Alignment(
    horizontal="center", vertical="center"
)
ws.row_dimensions[1].height = 38

ws.merge_cells("A2:B2")
ws["A2"] = "Phishing URL Detection | Held-out Test Evaluation"
ws["A2"].font = Font(
    name="Aptos", size=11, italic=True, color=blue
)
ws["A2"].alignment = Alignment(horizontal="center")

ws["A3"] = "Model"
ws["B3"] = test.get("Selected_Model", "Not available")
ws["A3"].font = Font(bold=True, color=white)
ws["A3"].fill = PatternFill("solid", fgColor=blue)
ws["B3"].font = Font(bold=True, color=dark)
ws["B3"].fill = PatternFill("solid", fgColor=light_blue)

# Chart from test metrics
chart = BarChart()
chart.type = "bar"
chart.style = 10
chart.title = "Model Performance Metrics"
chart.y_axis.title = "Metric"
chart.x_axis.title = "Score"
chart.height = 7
chart.width = 13

# Only percentage-like metrics are included in chart
chart_data = [
    ["Metric", "Score"],
    ["Accuracy", test.get("Accuracy", 0)],
    ["Precision", test.get("Phishing_Precision", 0)],
    ["Recall", test.get("Phishing_Recall", 0)],
    ["F1-Score", test.get("Phishing_F1", 0)],
    ["ROC-AUC", test.get("ROC_AUC", 0)]
]

for row in chart_data:
    ws.append(row)

# Place chart below the summary table
data = Reference(ws, min_col=2, min_row=11, max_row=15)
categories = Reference(ws, min_col=1, min_row=12, max_row=15)
chart.add_data(data, titles_from_data=True)
chart.set_categories(categories)
ws.add_chart(chart, "D5")

# Confusion matrix highlighting
cm = wb["Confusion Matrix"]

for row in cm.iter_rows(min_row=2, max_row=3, min_col=2, max_col=3):
    for cell in row:
        cell.fill = PatternFill("solid", fgColor=green)
        cell.font = Font(bold=True, color=dark, size=12)
        cell.alignment = Alignment(horizontal="center")

# Save final workbook
wb.save(OUTPUT_PATH)

# --------------------------------------------------
# VERIFY OUTPUT
# --------------------------------------------------

check = load_workbook(OUTPUT_PATH, data_only=True)

expected_sheets = [
    "Results Summary",
    "Test Performance",
    "Validation Comparison",
    "Confusion Matrix",
    "Project Details"
]

missing = [s for s in expected_sheets if s not in check.sheetnames]

if missing:
    raise RuntimeError(f"Missing workbook sheets: {missing}")

print("\n========================================")
print(" PHISHGUARD AI FINAL RESULTS CREATED")
print("========================================")
print(f"File: {OUTPUT_PATH}")
print(f"Sheets: {', '.join(check.sheetnames)}")
print(f"TP={tp}, FN={fn}, FP={fp}, TN={tn}")
print("Model was not retrained.")
print("========================================")

if os.name == "nt":
    os.startfile(OUTPUT_PATH)

#python ml_project/create_final_results.py