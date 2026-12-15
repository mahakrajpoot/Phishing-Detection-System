
import os
import sys
import json
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

from feature_extractor import extract_url_features

MODEL_PATH = os.path.join(BASE_DIR, "models", "url_model.joblib")
FEATURE_PATH = os.path.join(BASE_DIR, "models", "url_feature_names.json")

model = joblib.load(MODEL_PATH)

with open(FEATURE_PATH, "r") as f:
    feature_names = json.load(f)

test_urls = [
    "https://www.netflix.com",
    "https://www.netflix.com/",
    "https://www.netflix.com/in/",
    "https://www.netflix.com/in/login",
    "https://www.google.com",
    "https://www.google.com/",
    "https://www.google.com/search?q=test",
    "https://www.amazon.com",
    "https://www.wikipedia.org",
    "https://secure-login-netflix.example.com",
    "https://netflix.com.fake-site.example",
    "http://192.168.1.1/login"
]

rows = []

for url in test_urls:
    features = extract_url_features(url)

    input_data = pd.DataFrame(
        [[features[name] for name in feature_names]],
        columns=feature_names
    )

    prediction = int(model.predict(input_data)[0])
    probabilities = model.predict_proba(input_data)[0]

    phishing_index = list(model.classes_).index(0)
    phishing_probability = float(probabilities[phishing_index]) * 100

    result = "Phishing" if prediction == 0 else "Legitimate"

    rows.append({
        "URL": url,
        "Prediction": result,
        "Phishing_Probability": round(phishing_probability, 2),
        "Risk_Level_Current": (
            "High" if phishing_probability >= 70
            else "Medium" if phishing_probability >= 40
            else "Low"
        )
    })

results = pd.DataFrame(rows)

print("\n========== URL DETECTION AUDIT ==========\n")
print(results.to_string(index=False))

output_path = os.path.join(
    BASE_DIR, "reports", "url_detection_audit.csv"
)

results.to_csv(output_path, index=False)

print("\nAudit saved at:", output_path)
