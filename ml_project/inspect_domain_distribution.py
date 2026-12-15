
import pandas as pd
from urllib.parse import urlsplit
from collections import Counter
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

dataset_path = os.path.join(
    BASE_DIR,
    "ml_project",
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(dataset_path, usecols=["URL", "label"]).dropna()

def get_hostname(url):
    url = str(url).strip()

    if "://" not in url:
        url = "http://" + url

    try:
        return (urlsplit(url).hostname or "").lower()
    except Exception:
        return ""

df["Hostname"] = df["URL"].apply(get_hostname)

print("\n========== DOMAIN DISTRIBUTION AUDIT ==========")

print("\nTotal unique hostnames:", df["Hostname"].nunique())

print("\n========== TOP HOSTNAMES BY LABEL ==========")

for label, name in [(0, "PHISHING"), (1, "LEGITIMATE")]:
    print(f"\n--- {name} (label {label}) ---")

    counts = (
        df[df["label"] == label]["Hostname"]
        .value_counts()
        .head(15)
    )

    print(counts.to_string())

print("\n========== HOSTNAMES WITH BOTH LABELS ==========")

label_counts = df.groupby("Hostname")["label"].nunique()

mixed_domains = label_counts[label_counts > 1]

print("Hostnames having both labels:", len(mixed_domains))
print(mixed_domains.head(20).to_string())

print("\n========== HOSTNAME PATH PATTERN ==========")

df["Has_Path"] = df["URL"].apply(
    lambda x: bool(urlsplit(
        str(x) if "://" in str(x) else "http://" + str(x)
    ).path not in ("", "/"))
)

print(pd.crosstab(
    [df["label"], df["Has_Path"]],
    columns="Records"
))

print("\nAUDIT COMPLETED")
