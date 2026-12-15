
import os
import numpy as np
import pandas as pd
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

dataset_path = os.path.join(
    BASE_DIR, "ml_project", "PhiUSIIL_Phishing_URL_Dataset.csv"
)

split_path = os.path.join(
    BASE_DIR, "ml_project", "url_group_split_indices.npz"
)

print("Checking saved split...")

df = pd.read_csv(dataset_path, usecols=["URL", "label"]).dropna()
df = df.reset_index(drop=True)

def get_hostname(url):
    url = str(url).strip()
    if "://" not in url:
        url = "http://" + url
    try:
        return (urlsplit(url).hostname or "").lower()
    except Exception:
        return ""

df["Hostname"] = df["URL"].apply(get_hostname)

if not os.path.exists(split_path):
    print("Split file not found:", split_path)
    print("Please tell me the actual split file location.")
    raise SystemExit

split = np.load(split_path)

print("\nAvailable arrays:", split.files)

for key in split.files:
    print(key, "shape:", split[key].shape)

print("\nPlease share this output.")
