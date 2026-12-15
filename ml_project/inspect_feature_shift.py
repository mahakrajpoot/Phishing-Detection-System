
import os
import sys
import json
import joblib
import pandas as pd
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

from feature_extractor import extract_url_features

model = joblib.load(
    os.path.join(BASE_DIR, "models", "url_model.joblib")
)

with open(os.path.join(BASE_DIR, "models", "url_feature_names.json")) as f:
    feature_names = json.load(f)


def inspect(url):
    features = extract_url_features(url)

    X = pd.DataFrame(
        [[features[name] for name in feature_names]],
        columns=feature_names
    )

    probabilities = model.predict_proba(X)[0]
    phishing_index = list(model.classes_).index(0)

    return features, probabilities[phishing_index] * 100


pairs = [
    ("https://www.netflix.com", "https://www.netflix.com/"),
    ("https://www.google.com", "https://www.google.com/")
]

print("\n========== FEATURE DIFFERENCE AUDIT ==========")

for first, second in pairs:
    f1, p1 = inspect(first)
    f2, p2 = inspect(second)

    print(f"\nURL 1: {first}")
    print(f"Phishing probability: {p1:.2f}%")

    print(f"\nURL 2: {second}")
    print(f"Phishing probability: {p2:.2f}%")

    print("\nChanged features:")

    for name in feature_names:
        if f1[name] != f2[name]:
            print(f"{name}: {f1[name]} -> {f2[name]}")

# Inspect original training dataset
dataset_path = os.path.join(
    BASE_DIR, "ml_project", "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(dataset_path, usecols=["URL", "label"]).dropna()

def get_path_category(url):
    url = str(url).strip()

    if "://" not in url:
        url = "http://" + url

    try:
        path = urlsplit(url).path
        if path == "":
            return "Empty path"
        elif path == "/":
            return "Root slash"
        else:
            return "Other path"
    except Exception:
        return "Invalid URL"

df["Path_Category"] = df["URL"].apply(get_path_category)

print("\n========== TRAINING DATA PATH DISTRIBUTION ==========")

print(pd.crosstab(
    df["Path_Category"],
    df["label"],
    margins=True
).rename(columns={
    0: "Phishing",
    1: "Legitimate"
}))

print("\nLabel mapping: 0 = Phishing, 1 = Legitimate")
