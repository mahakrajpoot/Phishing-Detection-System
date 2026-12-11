
# ============================================================
# ADVANCED PHISHING DETECTION SYSTEM
# RAW URL BASED MACHINE LEARNING MODEL
# ============================================================

import os
import re
import json
import ipaddress
import warnings
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import joblib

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
# 1. PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    os.path.dirname(__file__),
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "models")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

print("=" * 60)
print("ADVANCED PHISHING DETECTION - MODEL TRAINING")
print("=" * 60)

# ------------------------------------------------------------
# 2. LOAD DATASET
# ------------------------------------------------------------

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

df = pd.read_csv(DATA_PATH)

required_columns = ["URL", "label"]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Dataset must contain URL and label columns.")

df = df[["URL", "label"]].dropna().copy()

df["URL"] = df["URL"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="coerce")

df = df.dropna()
df = df[df["URL"] != ""]
df["label"] = df["label"].astype(int)

# Dataset mapping: 0 = Phishing, 1 = Legitimate
df = df[df["label"].isin([0, 1])]

print("\nDataset loaded successfully!")
print("Total records:", len(df))
print("\nLabel distribution:")
print(df["label"].value_counts())

# ------------------------------------------------------------
# 3. RAW URL FEATURE EXTRACTION
# ------------------------------------------------------------

SUSPICIOUS_WORDS = [
    "login", "verify", "account", "secure",
    "update", "banking", "signin", "password",
    "confirm", "wallet", "payment", "support"
]

def extract_url_features(url):

    original_url = str(url).strip()
    normalized_url = original_url

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", normalized_url):
        normalized_url = "http://" + normalized_url

    try:
        parsed = urlsplit(normalized_url)
        hostname = (parsed.hostname or "").lower()
        path = parsed.path or ""
        query = parsed.query or ""
    except Exception:
        hostname = ""
        path = ""
        query = ""

    url_lower = original_url.lower()

    try:
        ipaddress.ip_address(hostname)
        is_ip = 1
    except ValueError:
        is_ip = 0

    letters = sum(c.isalpha() for c in original_url)
    digits = sum(c.isdigit() for c in original_url)

    special_chars = sum(
        not c.isalnum() for c in original_url
    )

    labels = hostname.split(".") if hostname else []

    try:
        port = parsed.port
        has_port = int(port is not None)
    except Exception:
        has_port = 0

    features = {
        "url_length": len(original_url),
        "hostname_length": len(hostname),
        "path_length": len(path),
        "query_length": len(query),

        "dot_count": original_url.count("."),
        "subdomain_count": max(0, len(labels) - 2),

        "hyphen_count": original_url.count("-"),
        "at_count": original_url.count("@"),
        "question_count": original_url.count("?"),
        "equal_count": original_url.count("="),
        "ampersand_count": original_url.count("&"),
        "percent_count": original_url.count("%"),

        "digit_count": digits,
        "digit_ratio": digits / max(len(original_url), 1),

        "letter_count": letters,
        "letter_ratio": letters / max(len(original_url), 1),

        "special_count": special_chars,
        "special_ratio": special_chars / max(len(original_url), 1),

        "is_https": int(parsed.scheme.lower() == "https"),
        "is_ip_address": is_ip,
        "has_punycode": int("xn--" in hostname),
        "has_port": has_port,

        "path_depth": len([p for p in path.split("/") if p]),
        "has_query": int(bool(query)),
        "has_fragment": int(bool(parsed.fragment)),

        "suspicious_word_count": sum(
            word in url_lower for word in SUSPICIOUS_WORDS
        )
    }

    return features


print("\nExtracting raw URL features...")

feature_data = pd.DataFrame(
    df["URL"].apply(extract_url_features).tolist()
)

X = feature_data.astype(float)
y = df["label"].reset_index(drop=True)
groups = df["URL"].reset_index(drop=True)

print("Feature extraction completed!")
print("Total URL features:", X.shape[1])
print("Feature matrix shape:", X.shape)

# ------------------------------------------------------------
# 4. GROUP-BASED TRAIN / VALIDATION / TEST SPLIT
# ------------------------------------------------------------

# Same URLs are kept in the same split.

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

val_relative, test_relative = next(
    split2.split(X_temp, y_temp, groups=groups_temp)
)

X_val = X_temp.iloc[val_relative]
y_val = y_temp.iloc[val_relative]

X_test = X_temp.iloc[test_relative]
y_test = y_temp.iloc[test_relative]

print("\nData split completed!")
print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Testing:", len(X_test))

assert set(groups.iloc[train_idx]).isdisjoint(
    set(groups.iloc[temp_idx])
)

assert set(groups_temp.iloc[val_relative]).isdisjoint(
    set(groups_temp.iloc[test_relative])
)

print("URL overlap check: PASSED")

# ------------------------------------------------------------
# 5. TRAIN MULTIPLE MODELS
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

print("\nTraining models...")

for name, model in candidate_models.items():

    print(f"\nTraining {name}...")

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

print("\nVALIDATION RESULTS:")
print(validation_df.round(4).to_string(index=False))

# ------------------------------------------------------------
# 6. SELECT BEST MODEL
# ------------------------------------------------------------

best_model_name = validation_df.sort_values(
    by=["Phishing_F1", "Phishing_Recall"],
    ascending=False
).iloc[0]["Model"]

best_model = trained_models[best_model_name]

print("\nSelected model:", best_model_name)

# ------------------------------------------------------------
# 7. FINAL TRAINING USING TRAIN + VALIDATION
# ------------------------------------------------------------

X_final_train = pd.concat([X_train, X_val])
y_final_train = pd.concat([y_train, y_val])

best_model.fit(X_final_train, y_final_train)

# ------------------------------------------------------------
# 8. FINAL TEST EVALUATION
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
print("FINAL TEST RESULTS")
print("=" * 60)

for key, value in test_results.items():
    print(f"{key}: {value}")

print("\nClassification Report:")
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
# 9. SAVE FINAL MODEL AND FEATURE INFORMATION
# ------------------------------------------------------------

model_file = os.path.join(MODEL_DIR, "url_model.joblib")

joblib.dump(best_model, model_file)

feature_file = os.path.join(MODEL_DIR, "url_feature_names.json")

with open(feature_file, "w") as f:
    json.dump(list(X.columns), f, indent=4)

results_file = os.path.join(
    REPORT_DIR, "url_model_test_results.json"
)

with open(results_file, "w") as f:
    json.dump(test_results, f, indent=4)

print("\n" + "=" * 60)
print("PROJECT MODEL SAVED SUCCESSFULLY!")
print("=" * 60)

print("Model:", model_file)
print("Features:", feature_file)
print("Test results:", results_file)

print("\nNEXT: Connect this model to the FastAPI backend.")
