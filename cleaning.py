"""
cleaning.py  —  Titanic Sections 3 (Cleaning) + 4 (Feature Engineering)
Outputs:
  output/titanic_clean.parquet
  output/cleaning_log.json
  output/cleaning_summary.txt
"""

import os, json, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
os.makedirs("output", exist_ok=True)

PYTHON = "C:/Users/NANO/AppData/Local/Programs/Python/Python315/python.exe"

# ─────────────────────────────────────────────────────────────
# LOAD
# ─────────────────────────────────────────────────────────────
df_raw = pd.read_csv("train.csv")
df = df_raw.copy()

lines = []        # printed summary
log  = []         # cleaning log entries

def section(title):
    bar = "=" * 60
    lines.append(f"\n{bar}\n  {title}\n{bar}")

def note(msg):
    lines.append(f"  {msg}")

# ─────────────────────────────────────────────────────────────
# SECTION 3 · CLEANING
# ─────────────────────────────────────────────────────────────
section("SECTION 3 · DATA QUALITY CHECKS & CLEANING")

# ── 3.1  Shape & dtypes ──────────────────────────────────────
note(f"Raw shape : {df.shape[0]} rows × {df.shape[1]} cols")
note("Dtypes:")
for col, dt in df.dtypes.items():
    note(f"  {col:<14} {str(dt)}")

# ── 3.2  Missing values ──────────────────────────────────────
note("\nMissing values (raw):")
for col in df.columns:
    n = df[col].isna().sum()
    if n:
        note(f"  {col:<14} {n:>4}  ({n/len(df)*100:.1f}%)")

# ── 3.3  Duplicate rows & IDs ────────────────────────────────
dup_rows = df.duplicated().sum()
dup_ids  = df["PassengerId"].duplicated().sum()
note(f"\nDuplicate rows : {dup_rows}")
note(f"Duplicate IDs  : {dup_ids}")
# No duplicates — nothing to drop.

# ── 3.4  Extra whitespace in string columns ──────────────────
str_cols = df.select_dtypes("object").columns.tolist()
for col in str_cols:
    before = df[col].dropna().str.strip().ne(df[col].dropna()).sum()
    if before:
        df[col] = df[col].str.strip()
        note(f"  Stripped leading/trailing spaces in '{col}': {before} cells fixed")
        log.append({"step": "3.4", "problem": f"Extra whitespace in {col}",
                    "fix": "str.strip()", "rows_affected": int(before)})

# ── 3.5  Valid-range checks ──────────────────────────────────
note("\nValid-range checks:")
# Age 0–120
age_bad = df["Age"].dropna().lt(0).sum() + df["Age"].dropna().gt(120).sum()
note(f"  Age outside [0,120]  : {age_bad}")

# Fare ≥ 0
fare_neg = df["Fare"].lt(0).sum()
note(f"  Fare < 0             : {fare_neg}")

# Fare = 0 (treat as unknown)
zero_fare = df["Fare"].eq(0).sum()
note(f"  Fare = 0             : {zero_fare}  → flag + fill with class median")

# Pclass ∈ {1,2,3}
bad_pclass = (~df["Pclass"].isin([1, 2, 3])).sum()
note(f"  Pclass ∉ {{1,2,3}}     : {bad_pclass}")

# Survived ∈ {0,1}
bad_surv = (~df["Survived"].isin([0, 1])).sum()
note(f"  Survived ∉ {{0,1}}     : {bad_surv}")

# SibSp / Parch ≥ 0
note(f"  SibSp < 0            : {df['SibSp'].lt(0).sum()}")
note(f"  Parch < 0            : {df['Parch'].lt(0).sum()}")

# ── 3.6  Outliers ────────────────────────────────────────────
note("\nOutliers (IQR rule, factor 1.5):")
num_check = ["Age", "Fare", "SibSp", "Parch"]
for col in num_check:
    s = df[col].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    n_out = s[(s < lo) | (s > hi)].count()
    note(f"  {col:<10}  IQR fences [{lo:.1f}, {hi:.1f}]  →  {n_out} outliers")

note("""
  Genuine-extreme decisions:
  • Age 80 (1 pax) — real; elderly passenger, kept as-is.
  • Fare 512.33 (3 pax, same ticket) — 1st-class suite, kept as-is.
  • SibSp 8 / Parch 6 — large family travelling together, kept as-is.
  All outliers represent real historical passengers; removing them
  would bias the survival analysis. Flagged, not dropped.""")

# ═════════════════════════════════════════════════════════════
# ACTUAL CLEANING STARTS HERE
# ─────────────────────────────────────────────────────────────

# ── C1  Extract Title (Mlle/Ms→Miss, Mme→Mrs, uncommon→Rare) ─
section("C1 · Title from Name")
df["Title"] = df["Name"].str.extract(r",\s*([^\.]+)\.")

title_map = {
    "Mlle": "Miss", "Ms": "Miss",           # aliases for Miss
    "Mme": "Mrs",                            # alias for Mrs
    "Lady": "Rare", "Countess": "Rare",
    "Capt": "Rare", "Col": "Rare", "Don": "Rare",
    "Dr": "Rare", "Major": "Rare", "Rev": "Rare",
    "Sir": "Rare", "Jonkheer": "Rare", "Dona": "Rare",
}
df["Title"] = df["Title"].replace(title_map)
# Titles kept as-is: Mr, Mrs, Miss, Master + mapped Rare

vc = df["Title"].value_counts()
note("Title distribution:")
for t, n in vc.items():
    note(f"  {t:<10} {n}")
log.append({"step": "C1", "problem": "Title not extracted from Name",
            "fix": "Regex extract; Mlle/Ms→Miss, Mme→Mrs, uncommon→Rare",
            "rows_affected": int(len(df))})

# ── C2  Age: flag missing, fill by Title median ───────────────
section("C2 · Age — flag + impute by Title median")
df["Age_missing"] = df["Age"].isna().astype(int)
before_age = int(df["Age"].isna().sum())
title_age_map = df.groupby("Title")["Age"].median()
note("Title age medians used for imputation:")
for t, v in title_age_map.items():
    note(f"  {t:<10} {v}")

global_age_median = df["Age"].median()
df["Age"] = df.apply(
    lambda r: title_age_map.get(r["Title"], global_age_median)
              if pd.isna(r["Age"]) else r["Age"],
    axis=1
)
after_age = int(df["Age"].isna().sum())
note(f"\nAge missing before: {before_age}  →  after: {after_age}")
log.append({"step": "C2", "problem": f"Age missing ({before_age} rows)",
            "fix": "Flag Age_missing=1; fill with Title-group median",
            "rows_affected": before_age - after_age})

# ── C3  Embarked: fill with mode ─────────────────────────────
section("C3 · Embarked — fill missing with mode")
emb_missing = int(df["Embarked"].isna().sum())
mode_emb = df["Embarked"].mode()[0]
df["Embarked"] = df["Embarked"].fillna(mode_emb)
note(f"Filled {emb_missing} missing Embarked values with mode = '{mode_emb}'")
note(f"Embarked distribution: {df['Embarked'].value_counts().to_dict()}")
log.append({"step": "C3", "problem": f"Embarked missing ({emb_missing} rows)",
            "fix": f"Filled with mode ('{mode_emb}')",
            "rows_affected": emb_missing})

# ── C4  Deck from Cabin (missing = Unknown) ──────────────────
section("C4 · Deck from Cabin (NaN → 'Unknown')")
cabin_missing = int(df["Cabin"].isna().sum())
df["Deck"] = df["Cabin"].str[0].fillna("Unknown")
note(f"Cabin missing: {cabin_missing} ({cabin_missing/len(df)*100:.1f}%) → assigned 'Unknown' deck")
note(f"Deck distribution: {df['Deck'].value_counts().to_dict()}")
log.append({"step": "C4", "problem": f"Cabin mostly missing ({cabin_missing} rows = {cabin_missing/len(df)*100:.0f}%)",
            "fix": "Extracted first letter as Deck; NaN → 'Unknown'",
            "rows_affected": cabin_missing})

# ── C5  Zero fares: flag + fill with class median ─────────────
section("C5 · Fare — flag zero fares + fill with class median")
df["Fare_zero"] = df["Fare"].eq(0).astype(int)
zero_rows = df["Fare_zero"].sum()
class_fare_median = df[df["Fare"] > 0].groupby("Pclass")["Fare"].median()
note(f"Zero fares found: {zero_rows}")
note("Class fare medians (non-zero passengers):")
for cls, med in class_fare_median.items():
    note(f"  Pclass {cls}: £{med:.4f}")

df["Fare"] = df.apply(
    lambda r: class_fare_median.get(r["Pclass"], df["Fare"].median())
              if r["Fare"] == 0 else r["Fare"],
    axis=1
)
note(f"Zero fares remaining after fill: {df['Fare'].eq(0).sum()}")
log.append({"step": "C5", "problem": f"Zero fares ({zero_rows} rows) — treated as unknown",
            "fix": "Flag Fare_zero=1; fill with Pclass group median of non-zero fares",
            "rows_affected": int(zero_rows)})

# ─────────────────────────────────────────────────────────────
# SECTION 4 · FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────
section("SECTION 4 · FEATURE ENGINEERING")

# ── F1  FamilySize & IsAlone ──────────────────────────────────
df["FamilySize"] = df["SibSp"] + df["Parch"] + 1
df["IsAlone"]    = (df["FamilySize"] == 1).astype(int)
note(f"FamilySize range: {df['FamilySize'].min()} – {df['FamilySize'].max()}")
note(f"IsAlone: {df['IsAlone'].sum()} solo passengers ({df['IsAlone'].mean()*100:.1f}%)")

# ── F2  FarePerPerson (Fare ÷ ticket-mates, not family) ───────
# Count passengers sharing each ticket number
ticket_counts = df.groupby("Ticket")["PassengerId"].transform("count")
df["FarePerPerson"] = df["Fare"] / ticket_counts
note(f"\nFarePerPerson range: £{df['FarePerPerson'].min():.2f} – £{df['FarePerPerson'].max():.2f}")
note(f"  (Fare divided by number of passengers sharing the same Ticket)")

# ── F3  AgeBand ───────────────────────────────────────────────
df["AgeBand"] = pd.cut(
    df["Age"],
    bins=[0, 12, 18, 35, 60, 120],
    labels=["Child", "Teen", "YoungAdult", "Adult", "Senior"]
)
note(f"\nAgeBand distribution:\n{df['AgeBand'].value_counts().sort_index().to_string()}")

# ── F4  FareBand (quantile-based) ────────────────────────────
df["FareBand"] = pd.qcut(df["Fare"], q=4, labels=["Low", "Mid", "High", "VHigh"])
note(f"\nFareBand distribution:\n{df['FareBand'].value_counts().sort_index().to_string()}")

# ── F5  Sex encoded for modelling ────────────────────────────
df["Sex_enc"] = (df["Sex"] == "male").astype(int)
note("\nSex_enc: male=1, female=0")

# ─────────────────────────────────────────────────────────────
# GROUPBY SUMMARIES
# ─────────────────────────────────────────────────────────────
section("GROUPBY SUMMARIES")

surv_sex   = df.groupby("Sex")["Survived"].agg(["count", "sum", "mean"]).rename(
    columns={"count": "Total", "sum": "Survived", "mean": "Rate"})
surv_sex["Rate"] = (surv_sex["Rate"] * 100).round(1)

surv_class = df.groupby("Pclass")["Survived"].agg(["count", "sum", "mean"]).rename(
    columns={"count": "Total", "sum": "Survived", "mean": "Rate"})
surv_class["Rate"] = (surv_class["Rate"] * 100).round(1)

surv_age   = df.groupby("AgeBand", observed=True)["Survived"].agg(
    ["count", "sum", "mean"]).rename(columns={"count": "Total", "sum": "Survived", "mean": "Rate"})
surv_age["Rate"] = (surv_age["Rate"] * 100).round(1)

surv_title = df.groupby("Title")["Survived"].agg(["count", "sum", "mean"]).rename(
    columns={"count": "Total", "sum": "Survived", "mean": "Rate"})
surv_title["Rate"] = (surv_title["Rate"] * 100).round(1)

surv_alone = df.groupby("IsAlone")["Survived"].agg(["count", "sum", "mean"]).rename(
    columns={"count": "Total", "sum": "Survived", "mean": "Rate"})
surv_alone["Rate"] = (surv_alone["Rate"] * 100).round(1)

fare_class  = df.groupby("Pclass")["Fare"].agg(["mean", "median", "min", "max"]).round(2)
age_title   = df.groupby("Title")["Age"].agg(["mean", "median", "min", "max"]).round(1)

note("Survival rate by Sex:")
note(surv_sex.to_string())
note("\nSurvival rate by Pclass:")
note(surv_class.to_string())
note("\nSurvival rate by AgeBand:")
note(surv_age.to_string())
note("\nSurvival rate by Title:")
note(surv_title.to_string())
note("\nSurvival rate by IsAlone (1=solo):")
note(surv_alone.to_string())
note("\nFare statistics by Pclass:")
note(fare_class.to_string())
note("\nAge statistics by Title:")
note(age_title.to_string())

# ─────────────────────────────────────────────────────────────
# PIVOT TABLES
# ─────────────────────────────────────────────────────────────
section("PIVOT TABLES")

pt_sex_class = df.pivot_table(
    values="Survived", index="Sex", columns="Pclass",
    aggfunc="mean").round(3) * 100
note("Pivot: Survival rate % — Sex × Pclass")
note(pt_sex_class.to_string())

pt_age_class = df.pivot_table(
    values="Survived", index="AgeBand", columns="Pclass",
    aggfunc="mean", observed=True).round(3) * 100
note("\nPivot: Survival rate % — AgeBand × Pclass")
note(pt_age_class.to_string())

pt_sex_age = df.pivot_table(
    values="Survived", index="Sex", columns="AgeBand",
    aggfunc="mean", observed=True).round(3) * 100
note("\nPivot: Survival rate % — Sex × AgeBand")
note(pt_sex_age.to_string())

pt_title_class = df.pivot_table(
    values="Survived", index="Title", columns="Pclass",
    aggfunc="mean").round(3) * 100
note("\nPivot: Survival rate % — Title × Pclass")
note(pt_title_class.to_string())

# ─────────────────────────────────────────────────────────────
# BEFORE / AFTER COMPARISON
# ─────────────────────────────────────────────────────────────
section("BEFORE / AFTER COMPARISON")

before_miss = df_raw.isna().sum()
after_miss  = df.isna().sum()
note("Missing values comparison:")
note(f"  {'Column':<14}  {'Before':>8}  {'After':>8}  {'Change':>8}")
for col in df_raw.columns:
    b = int(before_miss[col])
    a = int(after_miss.get(col, 0))
    chg = a - b
    if b or a:
        note(f"  {col:<14}  {b:>8}  {a:>8}  {chg:>+8}")

note(f"\nNew columns added: {[c for c in df.columns if c not in df_raw.columns]}")
note(f"Final shape : {df.shape[0]} rows × {df.shape[1]} cols")

# ─────────────────────────────────────────────────────────────
# CLEANING LOG
# ─────────────────────────────────────────────────────────────
section("CLEANING LOG")
note(f"{'Step':<6}  {'Problem':<48}  {'Rows affected':>14}")
note("-" * 72)
for entry in log:
    note(f"  {entry['step']:<6}  {entry['problem']:<48}  {entry['rows_affected']:>14}")

# ─────────────────────────────────────────────────────────────
# SAMPLE ROWS
# ─────────────────────────────────────────────────────────────
section("SAMPLE ROWS (first 5, engineered columns)")
feat_cols = ["PassengerId", "Survived", "Title", "Deck", "FamilySize",
             "IsAlone", "Fare", "FarePerPerson", "AgeBand", "FareBand",
             "Age_missing", "Fare_zero", "Sex_enc"]
note(df[feat_cols].head(5).to_string(index=False))

# ─────────────────────────────────────────────────────────────
# SAVE OUTPUTS
# ─────────────────────────────────────────────────────────────
section("SAVING OUTPUTS")

# Parquet
parquet_path = "output/titanic_clean.parquet"
df.to_parquet(parquet_path, index=False)
note(f"Saved parquet : {parquet_path}")

# Cleaning log JSON
log_path = "output/cleaning_log.json"
with open(log_path, "w", encoding="utf-8") as f:
    json.dump(log, f, indent=2)
note(f"Saved log     : {log_path}")

# Summary text
summary_path = "output/cleaning_summary.txt"
with open(summary_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
note(f"Saved summary : {summary_path}")

# ─────────────────────────────────────────────────────────────
# PRINT ALL OUTPUT
# ─────────────────────────────────────────────────────────────
print("\n".join(lines))
print("\n✅  cleaning.py complete")
