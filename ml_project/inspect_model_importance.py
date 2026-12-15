
import os
import json
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "domain_evaluation",
    "domain_extratrees.joblib"
)

FEATURE_PATH = os.path.join(
    BASE_DIR,
    "models",
    "domain_evaluation",
    "feature_names.json"
)

model = joblib.load(MODEL_PATH)

with open(FEATURE_PATH) as f:
    feature_names = json.load(f)

importance = pd.DataFrame({
    "Feature": feature_names,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    "Importance", ascending=False
)

print("\n========== TOP 26 FEATURE IMPORTANCE ==========")
print(importance.to_string(index=False))

output_path = os.path.join(
    BASE_DIR,
    "reports",
    "domain_evaluation",
    "feature_importance.csv"
)

importance.to_csv(output_path, index=False)

print("\nSaved:", output_path)
