import pandas as pd
import numpy as np
import io

df = pd.read_csv("train.csv")

SEP = "=" * 60

# ─────────────────────────────────────────────────────────────
# TASK 2.1  df.info()
# ─────────────────────────────────────────────────────────────
print(SEP)
print("TASK 2.1 — df.info()")
print(SEP)
buf = io.StringIO()
df.info(buf=buf, memory_usage="deep")
print(buf.getvalue())

# ─────────────────────────────────────────────────────────────
# TASK 2.2  Profile table
# ─────────────────────────────────────────────────────────────
print(SEP)
print("TASK 2.2 — Profile table: dtype | missing% | unique | example")
print(SEP)
rows = []
for col in df.columns:
    s = df[col]
    miss_n   = s.isna().sum()
    miss_pct = round(miss_n / len(df) * 100, 2)
    unique   = s.nunique()
    example  = str(s.dropna().iloc[0]) if miss_n < len(df) else "ALL MISSING"
    rows.append((col, str(s.dtype), miss_n, f"{miss_pct}%", unique, example))

hdr = f"{'Column':<15} {'Dtype':<10} {'Missing':>7} {'Miss%':>7} {'Unique':>7}  Example"
print(hdr)
print("-" * 70)
for r in rows:
    print(f"{r[0]:<15} {r[1]:<10} {r[2]:>7} {r[3]:>7} {r[4]:>7}  {r[5][:40]}")

# ─────────────────────────────────────────────────────────────
# TASK 2.3  Classify every column
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.3 — Column classification")
print(SEP)
classifications = {
    "PassengerId": "ID",
    "Survived":    "ordinal (binary target: 0/1)",
    "Pclass":      "ordinal (1 > 2 > 3 — ordered rank)",
    "Name":        "free text (contains extractable title)",
    "Sex":         "categorical nominal (male / female)",
    "Age":         "numeric continuous (years, fractional for infants)",
    "SibSp":       "numeric discrete (integer count 0–8)",
    "Parch":       "numeric discrete (integer count 0–6)",
    "Ticket":      "free text / ID (not analytically useful raw)",
    "Fare":        "numeric continuous (£, heavily right-skewed)",
    "Cabin":       "free text (extractable: deck letter)",
    "Embarked":    "categorical nominal (S / C / Q)",
}
print(f"{'Column':<15} {'Classification'}")
print("-" * 55)
for col, cls in classifications.items():
    print(f"  {col:<13}  {cls}")

# ─────────────────────────────────────────────────────────────
# TASK 2.4  Duplicate rows and duplicate IDs
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.4 — Duplicate rows and duplicate IDs")
print(SEP)
dup_rows = df.duplicated().sum()
dup_ids  = df["PassengerId"].duplicated().sum()
print(f"Duplicate full rows : {dup_rows}  {'✅ None' if dup_rows == 0 else '⚠️  FOUND'}")
print(f"Duplicate IDs       : {dup_ids}   {'✅ None' if dup_ids == 0 else '⚠️  FOUND'}")
if dup_rows > 0:
    print(df[df.duplicated(keep=False)])

# ─────────────────────────────────────────────────────────────
# TASK 2.5  Numeric summary — describe().T
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.5 — Numeric summary: describe().T")
print(SEP)
desc = df.describe().T.round(3)
print(desc.to_string())
print()
print("⚠️  Impossible / suspicious values check:")
checks = [
    ("Age",   df["Age"].min(),  df["Age"].max(),  "expect 0–120",  0,  120),
    ("Fare",  df["Fare"].min(), df["Fare"].max(),  "expect ≥ 0",    0,  5000),
    ("SibSp", df["SibSp"].min(),df["SibSp"].max(), "expect 0–10",   0,  10),
    ("Parch", df["Parch"].min(),df["Parch"].max(), "expect 0–10",   0,  10),
    ("Pclass",df["Pclass"].min(),df["Pclass"].max(),"expect 1–3",   1,  3),
]
for col, mn, mx, note, lo, hi in checks:
    flag = "✅ OK" if lo <= mn and mx <= hi else "❌ OUT OF RANGE"
    print(f"  {col:<8}  min={mn}  max={mx}  ({note})  → {flag}")

# ─────────────────────────────────────────────────────────────
# TASK 2.6  Categorical summary — describe(include="object").T
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.6 — Categorical summary: describe(include='object').T")
print(SEP)
cat_desc = df.describe(include="object").T
print(cat_desc.to_string())

# ─────────────────────────────────────────────────────────────
# TASK 2.7  Missing-value map
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.7 — Missing-value map")
print(SEP)
miss = df.isnull().sum()
miss_pct = (miss / len(df) * 100).round(2)
miss_df = pd.DataFrame({"missing_count": miss, "missing_%": miss_pct})
miss_df = miss_df[miss_df["missing_count"] > 0].sort_values("missing_%", ascending=False)
if len(miss_df):
    print(miss_df.to_string())
else:
    print("No missing values!")
print()
# Do Age and Cabin go missing TOGETHER?
both_missing = (df["Age"].isna() & df["Cabin"].isna()).sum()
age_only     = (df["Age"].isna() & df["Cabin"].notna()).sum()
cabin_only   = (df["Age"].notna() & df["Cabin"].isna()).sum()
print(f"Age AND Cabin both missing : {both_missing} rows")
print(f"Only Age missing           : {age_only} rows")
print(f"Only Cabin missing         : {cabin_only} rows")
print("→ Age and Cabin missing independently (different passengers)")

# ─────────────────────────────────────────────────────────────
# TASK 2.8  Data dictionary
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.8 — Data dictionary")
print(SEP)
data_dict = [
    ("PassengerId", "ID",                   "Row counter",        "integer",  "none",    "No issues"),
    ("Survived",    "ordinal / target",      "0=died, 1=survived", "binary",   "none",    "No issues"),
    ("Pclass",      "ordinal",               "Ticket class 1–3",   "integer",  "rank",    "No issues"),
    ("Name",        "free text",             "Full passenger name", "string",   "none",    "Title buried inside; needs extraction"),
    ("Sex",         "categorical nominal",   "male / female",      "string",   "none",    "No issues"),
    ("Age",         "numeric continuous",    "Age in years",       "float",    "years",   "19.9% missing — impute by title"),
    ("SibSp",       "numeric discrete",      "Siblings+spouses",   "integer",  "count",   "No issues; max=8 valid"),
    ("Parch",       "numeric discrete",      "Parents+children",   "integer",  "count",   "No issues; max=6 valid"),
    ("Ticket",      "free text / ID",        "Ticket number",      "string",   "none",    "Not unique; families share tickets"),
    ("Fare",        "numeric continuous",    "Ticket price",       "float",    "£",       "Heavily right-skewed (skew=4.8); min=0 suspicious"),
    ("Cabin",       "free text",             "Cabin number",       "string",   "none",    "77% missing; extract deck letter"),
    ("Embarked",    "categorical nominal",   "Boarding port S/C/Q","string",   "none",    "2 missing — fill with mode (S)"),
]
hdr2 = f"{'Column':<13} {'Type':<22} {'Meaning':<22} {'Dtype':<8} {'Unit':<7}  Problems"
print(hdr2)
print("-" * 100)
for r in data_dict:
    print(f"  {r[0]:<11} {r[1]:<22} {r[2]:<22} {r[3]:<8} {r[4]:<7}  {r[5]}")

# ─────────────────────────────────────────────────────────────
# TASK 2.9  Per-column profiles
# ─────────────────────────────────────────────────────────────
print()
print(SEP)
print("TASK 2.9 — Individual column profiles")
print(SEP)

num_cols = ["PassengerId","Survived","Pclass","Age","SibSp","Parch","Fare"]
cat_cols = ["Name","Sex","Ticket","Cabin","Embarked"]

for col in df.columns:
    s = df[col]
    miss_n   = int(s.isna().sum())
    miss_pct = round(miss_n / len(df) * 100, 2)
    unique   = int(s.nunique())
    print(f"\n  ── {col} ──")
    print(f"    Type       : {s.dtype}")
    print(f"    Missing    : {miss_n} ({miss_pct}%)")
    print(f"    Unique vals: {unique}")
    if s.dtype in [np.int64, np.float64]:
        print(f"    Min        : {s.min()}")
        print(f"    Max        : {s.max()}")
        print(f"    Mean       : {round(s.mean(),3)}")
        print(f"    Median     : {s.median()}")
    else:
        top = s.value_counts().head(3)
        for val, cnt in top.items():
            print(f"    Top value  : {str(val)[:40]!r}  ({cnt} times, {cnt/len(df)*100:.1f}%)")
