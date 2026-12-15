
import os
import pandas as pd
import tldextract

from sklearn.model_selection import GroupShuffleSplit

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR,
    "ml_project",
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

REPORT_DIR = os.path.join(BASE_DIR, "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

print("=" * 60)
print("DOMAIN-WISE SPLIT AUDIT")
print("=" * 60)

# Load dataset using same cleaning logic as training script
df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])

df = df.dropna().copy()
df["URL"] = df["URL"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="coerce")
df = df.dropna()
df = df[df["URL"] != ""]
df["label"] = df["label"].astype(int)
df = df[df["label"].isin([0, 1])]
df = df.reset_index(drop=True)

# Extract registrable domains
def get_domain(url):
    result = tldextract.extract(str(url))
    return result.top_domain_under_public_suffix or result.fqdn.lower()

df["Domain"] = df["URL"].apply(get_domain)

print("\nTotal records:", len(df))
print("Unique registrable domains:", df["Domain"].nunique())

print("\nDomain label distribution:")
print(pd.crosstab(df["label"], df["Domain"].nunique()))

print("\nCreating domain-wise 70/15/15 split...")

# Split 1: 70% train, 30% temporary
split1 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.30,
    random_state=42
)

train_idx, temp_idx = next(
    split1.split(df, df["label"], groups=df["Domain"])
)

train = df.iloc[train_idx].copy()
temp = df.iloc[temp_idx].copy()

# Split 2: 15% validation, 15% test
split2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_rel, test_rel = next(
    split2.split(temp, temp["label"], groups=temp["Domain"])
)

validation = temp.iloc[val_rel].copy()
test = temp.iloc[test_rel].copy()

# Verify domain separation
train_domains = set(train["Domain"])
val_domains = set(validation["Domain"])
test_domains = set(test["Domain"])

print("\n========== SPLIT SUMMARY ==========")

for name, part in [
    ("Train", train),
    ("Validation", validation),
    ("Test", test)
]:
    print(f"\n{name}:")
    print("Records:", len(part))
    print("Unique domains:", part["Domain"].nunique())
    print("Phishing:", (part["label"] == 0).sum())
    print("Legitimate:", (part["label"] == 1).sum())

print("\n========== DOMAIN OVERLAP ==========")
print("Train vs Validation:", len(train_domains & val_domains))
print("Train vs Test:", len(train_domains & test_domains))
print("Validation vs Test:", len(val_domains & test_domains))

# Save audit outputs only; existing model remains untouched
summary = pd.DataFrame([
    {
        "Split": name,
        "Records": len(part),
        "Unique_Domains": part["Domain"].nunique(),
        "Phishing": (part["label"] == 0).sum(),
        "Legitimate": (part["label"] == 1).sum()
    }
    for name, part in [
        ("Train", train),
        ("Validation", validation),
        ("Test", test)
    ]
])

summary.to_csv(
    os.path.join(REPORT_DIR, "domain_split_summary.csv"),
    index=False
)

print("\nAudit saved: reports/domain_split_summary.csv")
print("\nDOMAIN SPLIT AUDIT COMPLETED")
