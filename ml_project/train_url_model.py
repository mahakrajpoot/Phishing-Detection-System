
# ============================================================
# PHISHGUARD AI - DOMAIN-WISE MODEL TRAINING
# Shared Backend Feature Extractor
# ============================================================

import os
import sys
import json
import warnings

import numpy as np
import pandas as pd
import joblib
import tldextract

from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PROJECT PATHS AND IMPORTS
# ------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from backend.feature_extractor import extract_url_features

DATA_PATH = os.path.join(
    PROJECT_ROOT,
    "ml_project",
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

MODEL_DIR = os.path.join(PROJECT_ROOT, "models")
REPORT_DIR = os.path.join(PROJECT_ROOT, "reports")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

print("=" * 60)
print("PHISHGUARD AI - MODEL TRAINING")
print("=" * 60)

# ------------------------------------------------------------
# 2. LOAD DATASET
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])

df = df.dropna().copy()
df["URL"] = df["URL"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="coerce")

df = df.dropna()
df = df[df["URL"] != ""]
df["label"] = df["label"].astype(int)
df = df[df["label"].isin([0, 1])]

df = df.drop_duplicates(subset=["URL", "label"]).reset_index(drop=True)

print("\nDataset loaded:", len(df))
print("\nLabel distribution:")
print(df["label"].value_counts())

# ------------------------------------------------------------
# 3. DOMAIN GROUP EXTRACTION
# ------------------------------------------------------------

extractor = tldextract.TLDExtract(suffix_list_urls=())

def get_domain(url):

    try:
        result = extractor(url)

        domain = result.top_domain_under_public_suffix

        if domain:
            return domain

        return result.domain or url

    except Exception:
        return url

groups = df["URL"].apply(get_domain)

print("\nUnique registrable domains:", groups.nunique())

# ------------------------------------------------------------
# 4. SHARED FEATURE EXTRACTION
# ------------------------------------------------------------

print("\nExtracting URL features...")

feature_data = pd.DataFrame(
    df["URL"].apply(extract_url_features).tolist()
)

X = feature_data.astype(float)
y = df["label"].reset_index(drop=True)
groups = groups.reset_index(drop=True)

print("Feature extraction completed!")
print("Feature count:", X.shape[1])

# ------------------------------------------------------------
# 5. DOMAIN-WISE TRAIN / VALIDATION / TEST SPLIT
# ------------------------------------------------------------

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
groups_temp = groups.iloc[temp_idx]

X_temp = X.iloc[temp_idx]
y_temp = y.iloc[temp_idx]

split2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_relative, test_relative = next(
    split2.split(X_temp, y_temp, groups=groups_temp)
)

X_val = X_temp.iloc[val_relative]
y_val = y_temp.iloc[val_relative]

X_test = X_temp.iloc[test_relative]
y_test = y_temp.iloc[test_relative]

train_domains = set(groups.iloc[train_idx])
val_domains = set(groups_temp.iloc[val_relative])
test_domains = set(groups_temp.iloc[test_relative])

assert train_domains.isdisjoint(val_domains)
assert train_domains.isdisjoint(test_domains)
assert val_domains.isdisjoint(test_domains)

print("\nDOMAIN SPLIT COMPLETED")
print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Testing:", len(X_test))
print("Domain overlap: ZERO")

# ------------------------------------------------------------
# 6. TRAIN CANDIDATE MODELS
# ------------------------------------------------------------

candidate_models = {

    "ExtraTrees": ExtraTreesClassifier(
        n_estimators=250,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),

    "RandomForest": RandomForestClassifier(
        n_estimators=250,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
}

validation_results = []
trained_models = {}

print("\nTRAINING MODELS...")

for name, model in candidate_models.items():

    print("\nTraining:", name)

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)
    probabilities = model.predict_proba(X_val)

    phishing_index = list(model.classes_).index(0)
    phishing_scores = probabilities[:, phishing_index]

    results = {
        "Model": name,
        "Accuracy": accuracy_score(y_val, predictions),
        "Phishing_Precision": precision_score(
            y_val, predictions, pos_label=0, zero_division=0
        ),
        "Phishing_Recall": recall_score(
            y_val, predictions, pos_label=0, zero_division=0
        ),
        "Phishing_F1": f1_score(
            y_val, predictions, pos_label=0, zero_division=0
        ),
        "ROC_AUC": roc_auc_score(
            (y_val == 0).astype(int), phishing_scores
        )
    }

    validation_results.append(results)
    trained_models[name] = model

validation_df = pd.DataFrame(validation_results)

validation_df.to_csv(
    os.path.join(REPORT_DIR, "url_model_validation.csv"),
    index=False
)

print("\nVALIDATION RESULTS")
print(validation_df.round(4).to_string(index=False))

# ------------------------------------------------------------
# 7. SELECT BEST MODEL
# ------------------------------------------------------------

best_model_name = validation_df.sort_values(
    by=["Phishing_F1", "Phishing_Recall"],
    ascending=False
).iloc[0]["Model"]

best_model = trained_models[best_model_name]

print("\nSelected model:", best_model_name)

# ------------------------------------------------------------
# 8. FINAL TRAINING
# ------------------------------------------------------------

X_final_train = pd.concat([X_train, X_val])
y_final_train = pd.concat([y_train, y_val])

best_model.fit(X_final_train, y_final_train)

# ------------------------------------------------------------
# 9. FINAL TEST
# ------------------------------------------------------------

test_predictions = best_model.predict(X_test)
test_probabilities = best_model.predict_proba(X_test)

phishing_index = list(best_model.classes_).index(0)
phishing_scores = test_probabilities[:, phishing_index]

tn, fp, fn, tp = confusion_matrix(
    y_test,
    test_predictions,
    labels=[1, 0]
).ravel()

test_results = {
    "Selected_Model": best_model_name,
    "Accuracy": accuracy_score(y_test, test_predictions),
    "Phishing_Precision": precision_score(
        y_test, test_predictions, pos_label=0, zero_division=0
    ),
    "Phishing_Recall": recall_score(
        y_test, test_predictions, pos_label=0, zero_division=0
    ),
    "Phishing_F1": f1_score(
        y_test, test_predictions, pos_label=0, zero_division=0
    ),
    "ROC_AUC": roc_auc_score(
        (y_test == 0).astype(int), phishing_scores
    ),
    "True_Positives": int(tp),
    "False_Negatives": int(fn),
    "False_Positives": int(fp),
    "True_Negatives": int(tn)
}

print("\n" + "=" * 60)
print("FINAL DOMAIN-WISE TEST RESULTS")
print("=" * 60)

for key, value in test_results.items():
    print(f"{key}: {value}")

print("\nCLASSIFICATION REPORT")

print(
    classification_report(
        y_test,
        test_predictions,
        labels=[0, 1],
        target_names=["Phishing", "Legitimate"],
        zero_division=0
    )
)

# ------------------------------------------------------------
# 10. SAVE MODEL AND REPORTS
# ------------------------------------------------------------

joblib.dump(
    best_model,
    os.path.join(MODEL_DIR, "url_model.joblib")
)

with open(
    os.path.join(MODEL_DIR, "url_feature_names.json"), "w"
) as f:
    json.dump(list(X.columns), f, indent=4)

with open(
    os.path.join(REPORT_DIR, "url_model_test_results.json"), "w"
) as f:
    json.dump(test_results, f, indent=4)

print("\nMODEL SAVED SUCCESSFULLY!")
print("Model:", os.path.join(MODEL_DIR, "url_model.joblib"))
print("Training completed.")
