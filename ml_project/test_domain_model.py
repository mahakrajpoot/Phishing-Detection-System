
import os
import sys
import json
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.feature_extractor import extract_url_features

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "domain_evaluation",
    "domain_extratrees.joblib"
)

FEATURE_PATH = os.path.join(
    BASE_DIR, "models", "domain_evaluation",
    "feature_names.json"
)

model = joblib.load(MODEL_PATH)

with open(FEATURE_PATH) as f:
    feature_names = json.load(f)

test_urls = [
    "https://www.netflix.com",
    "https://www.netflix.com/",
    "https://www.netflix.com/in/",
    "https://www.google.com",
    "https://www.google.com/",
    "https://www.google.com/search?q=test",
    "https://www.amazon.com",
    "https://www.wikipedia.org/",
    "https://secure-login-netflix.example.com",
    "https://netflix.com.fake-site.example",
    "http://192.168.1.1/login"
]

results = []

for url in test_urls:
    features = extract_url_features(url)

    X = pd.DataFrame(
        [[features[name] for name in feature_names]],
        columns=feature_names
    )

    probabilities = model.predict_proba(X)[0]
    phishing_index = list(model.classes_).index(0)

    risk = probabilities[phishing_index] * 100

    results.append({
        "URL": url,
        "Prediction": "Phishing" if risk >= 50 else "Legitimate",
        "Phishing_Probability": round(risk, 2)
    })

result_df = pd.DataFrame(results)

print("\n========== NEW MODEL URL TEST ==========")
print(result_df.to_string(index=False))

output_path = os.path.join(
    BASE_DIR, "reports", "domain_evaluation",
    "domain_model_url_tests.csv"
)

result_df.to_csv(output_path, index=False)

print("\nSaved:", output_path)
