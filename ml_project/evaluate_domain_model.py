
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.feature_extractor import extract_url_features

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "ml_project", "PhiUSIIL_Phishing_URL_Dataset.csv"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR, "reports", "domain_evaluation"
)

MODEL_DIR = os.path.join(
    BASE_DIR, "models", "domain_evaluation"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

print("=" * 60)
print("DOMAIN-WISE PHISHING MODEL EVALUATION")
print("=" * 60)

# 1. Load and clean dataset
df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])

df = df.dropna().copy()
df["URL"] = df["URL"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="coerce")
df = df.dropna()
df = df[df["URL"] != ""]
df["label"] = df["label"].astype(int)
df = df[df["label"].isin([0, 1])]
df = df.reset_index(drop=True)

print("\nDataset records:", len(df))

# 2. Recreate the same domain grouping
import tldextract

def get_domain(url):
    result = tldextract.extract(str(url))
    return result.top_domain_under_public_suffix or result.fqdn.lower()

df["Domain"] = df["URL"].apply(get_domain)

# 3. Extract the exact backend features
print("\nExtracting 26 URL features...")

features = pd.DataFrame(
    df["URL"].apply(extract_url_features).tolist()
).astype(float)

X = features
y = df["label"]
groups = df["Domain"]

feature_names = list(X.columns)

# 4. Domain-wise 70/15/15 split
split1 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.30,
    random_state=42
)

train_idx, temp_idx = next(
    split1.split(X, y, groups=groups)
)

X_train = X.iloc[train_idx]
y_train = y.iloc[train_idx]

X_temp = X.iloc[temp_idx]
y_temp = y.iloc[temp_idx]
groups_temp = groups.iloc[temp_idx]

split2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_idx, test_idx = next(
    split2.split(X_temp, y_temp, groups=groups_temp)
)

X_val = X_temp.iloc[val_idx]
y_val = y_temp.iloc[val_idx]

X_test = X_temp.iloc[test_idx]
y_test = y_temp.iloc[test_idx]

print("\nSplit sizes:")
print("Train:", len(X_train))
print("Validation:", len(X_val))
print("Test:", len(X_test))

# 5. Verify domain separation
train_domains = set(groups.iloc[train_idx])
temp_domains = set(groups_temp)

val_domains = set(groups_temp.iloc[val_idx])
test_domains = set(groups_temp.iloc[test_idx])

assert train_domains.isdisjoint(val_domains)
assert train_domains.isdisjoint(test_domains)
assert val_domains.isdisjoint(test_domains)

print("\nDomain overlap check: PASSED")

# 6. Train ExtraTrees model
print("\nTraining ExtraTrees model...")

model = ExtraTreesClassifier(
    n_estimators=250,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# 7. Validation evaluation
val_predictions = model.predict(X_val)
val_probabilities = model.predict_proba(X_val)[
    :, list(model.classes_).index(0)
]

# 8. Final test evaluation
test_predictions = model.predict(X_test)
test_probabilities = model.predict_proba(X_test)[
    :, list(model.classes_).index(0)
]

def calculate_metrics(y_true, predictions, probabilities):
    return {
        "accuracy": accuracy_score(y_true, predictions),
        "phishing_precision": precision_score(
            y_true, predictions, pos_label=0, zero_division=0
        ),
        "phishing_recall": recall_score(
            y_true, predictions, pos_label=0, zero_division=0
        ),
        "phishing_f1": f1_score(
            y_true, predictions, pos_label=0, zero_division=0
        ),
        "roc_auc": roc_auc_score(
            (y_true == 0).astype(int), probabilities
        )
    }

validation_metrics = calculate_metrics(
    y_val, val_predictions, val_probabilities
)

test_metrics = calculate_metrics(
    y_test, test_predictions, test_probabilities
)

print("\n========== VALIDATION RESULTS ==========")
for key, value in validation_metrics.items():
    print(f"{key}: {value:.4f}")

print("\n========== FINAL TEST RESULTS ==========")
for key, value in test_metrics.items():
    print(f"{key}: {value:.4f}")

print("\n========== TEST CONFUSION MATRIX ==========")
print("Rows = Actual [Phishing, Legitimate]")
print("Columns = Predicted [Phishing, Legitimate]")
print(confusion_matrix(y_test, test_predictions, labels=[0, 1]))

print("\n========== CLASSIFICATION REPORT ==========")
print(classification_report(
    y_test,
    test_predictions,
    labels=[0, 1],
    target_names=["Phishing", "Legitimate"],
    zero_division=0
))

# 9. Save separate evaluation model and reports
joblib.dump(
    model,
    os.path.join(MODEL_DIR, "domain_extratrees.joblib")
)

with open(
    os.path.join(MODEL_DIR, "feature_names.json"), "w"
) as f:
    json.dump(feature_names, f, indent=4)

results = {
    "model": "ExtraTreesClassifier",
    "split_method": "registrable_domain_group_split",
    "label_mapping": {
        "0": "Phishing",
        "1": "Legitimate"
    },
    "validation": validation_metrics,
    "test": test_metrics
}

with open(
    os.path.join(OUTPUT_DIR, "domain_evaluation_results.json"), "w"
) as f:
    json.dump(results, f, indent=4)

print("\nEvaluation model saved in:", MODEL_DIR)
print("Results saved in:", OUTPUT_DIR)
print("\nDOMAIN-WISE EVALUATION COMPLETED")
