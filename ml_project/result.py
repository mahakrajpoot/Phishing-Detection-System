
import os

import json
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

REPORT_DIR = os.path.join(BASE_DIR, "reports")

# Load saved results
with open(
    os.path.join(REPORT_DIR, "url_model_test_results.json"),
    "r"
) as f:
    test = json.load(f)

validation = pd.read_csv(
    os.path.join(REPORT_DIR, "url_model_validation.csv")
)

# Final test metrics
test_table = pd.DataFrame([
    ["Selected Model", test["Selected_Model"]],
    ["Accuracy", test["Accuracy"]],
    ["Phishing Precision", test["Phishing_Precision"]],
    ["Phishing Recall", test["Phishing_Recall"]],
    ["Phishing F1-Score", test["Phishing_F1"]],
    ["ROC-AUC", test["ROC_AUC"]],
    ["True Positives", test["True_Positives"]],
    ["False Negatives", test["False_Negatives"]],
    ["False Positives", test["False_Positives"]],
    ["True Negatives", test["True_Negatives"]],
], columns=["Performance Metric", "Result"])

# Confusion matrix
confusion = pd.DataFrame(
    [
        [test["True_Positives"], test["False_Negatives"]],
        [test["False_Positives"], test["True_Negatives"]]
    ],
    index=["Actual Phishing", "Actual Legitimate"],
    columns=["Predicted Phishing", "Predicted Legitimate"]
)

# Methodology notes
notes = pd.DataFrame({
    "Project Information": [
        "Project: Phishing Detection System",
        "Dataset: PhiUSIIL",
        "Model selection: Validation performance",
        "Evaluation: Domain-wise train/validation/test split",
        "Domain overlap between splits: Zero",
        "Label mapping: 0 = Phishing, 1 = Legitimate",
        "Note: Results are dataset-specific, not a guarantee of real-world accuracy."
    ]
})

# Save Excel workbook
excel_path = os.path.join(
    REPORT_DIR, "Phishing_Model_Performance_Report.xlsx"
)

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:

    test_table.to_excel(
        writer, sheet_name="Test Performance", index=False
    )

    validation.to_excel(
        writer, sheet_name="Validation Comparison", index=False
    )

    confusion.to_excel(
        writer, sheet_name="Confusion Matrix"
    )

    notes.to_excel(
        writer, sheet_name="Project Details", index=False
    )

    # Basic formatting
    for sheet in writer.book.worksheets:
        sheet.freeze_panes = "A2"
        sheet.column_dimensions["A"].width = 32
        sheet.column_dimensions["B"].width = 25
        sheet.column_dimensions["C"].width = 25

print("\nREPORT CREATED SUCCESSFULLY!")
print(excel_path)
# Automatically open Excel report
if os.name == "nt":
    os.startfile(excel_path)
#python ml_project/result.py