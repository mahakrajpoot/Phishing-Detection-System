
import os
import pandas as pd
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR,
    "ml_project",
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(DATA_PATH, usecols=["URL", "label"]).dropna()

df["URL"] = df["URL"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="coerce")
df = df.dropna()
df["label"] = df["label"].astype(int)

def inspect_url(url):
    if "://" not in url:
        url = "http://" + url

    parsed = urlsplit(url)

    return pd.Series({
        "HTTPS": int(parsed.scheme.lower() == "https"),
        "Path_Length": len(parsed.path or ""),
        "Path_Depth": len([
            p for p in (parsed.path or "").split("/") if p
        ]),
        "Has_Query": int(bool(parsed.query)),
        "Digit_Ratio": sum(c.isdigit() for c in url) / max(len(url), 1)
    })

print("Extracting dataset features...")
df = pd.concat([df, df["URL"].apply(inspect_url)], axis=1)

print("\n========== HTTPS DISTRIBUTION ==========")
print(pd.crosstab(
    df["HTTPS"], df["label"],
    normalize="columns"
).round(4) * 100)

print("\n========== PATH LENGTH DISTRIBUTION ==========")
df["Path_Category"] = pd.cut(
    df["Path_Length"],
    bins=[-1, 0, 1, 10, 30, 10000],
    labels=["No path", "Root slash", "1-10", "11-30", "Above 30"]
)

print(pd.crosstab(
    df["Path_Category"], df["label"],
    normalize="columns"
).round(4) * 100)

print("\n========== DIGIT RATIO DISTRIBUTION ==========")
df["Digit_Category"] = pd.cut(
    df["Digit_Ratio"],
    bins=[-0.001, 0, 0.05, 0.15, 1],
    labels=["Zero", "0-5%", "5-15%", "Above 15%"]
)

print(pd.crosstab(
    df["Digit_Category"], df["label"],
    normalize="columns"
).round(4) * 100)

print("\nLabel mapping: 0 = Phishing, 1 = Legitimate")
print("\nFEATURE BIAS AUDIT COMPLETED")
