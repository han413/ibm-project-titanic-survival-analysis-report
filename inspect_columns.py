import pandas as pd

df = pd.read_csv("train.csv")

print("=" * 60)
print("EVERY COLUMN — meaning, stats, sample values")
print("=" * 60)

cols_info = [
    ("PassengerId", "A unique number assigned to each passenger. Just a row counter — no real meaning beyond identification."),
    ("Survived",    "The target variable. 0 = the person died in the disaster. 1 = the person survived and was rescued."),
    ("Pclass",      "Passenger class — 1st, 2nd or 3rd. A proxy for wealth and social status. Also determined cabin location on the ship."),
    ("Name",        "Full name of the passenger. Contains the title (Mr, Mrs, Miss, Master, Dr…) which is a clue to age and social role."),
    ("Sex",         "Passenger's sex: male or female. The single most powerful predictor of survival due to 'women first' evacuation policy."),
    ("Age",         "Age in years. Children under 1 have fractional ages (e.g. 0.42). 177 values are missing — the biggest data quality issue."),
    ("SibSp",       "Number of siblings + spouses travelling with this passenger on the same ticket. 0 means they had no partner/sibling aboard."),
    ("Parch",       "Number of parents + children travelling with this passenger. Combined with SibSp, it tells us family size."),
    ("Ticket",      "The ticket number. Not meaningful on its own, but families share the same ticket number — useful for grouping."),
    ("Fare",        "The ticket price paid in British pounds (£). Strongly correlated with class. Ranges from £0 to £512 — extremely skewed."),
    ("Cabin",       "Cabin number (e.g. C85, E46). The letter = deck level (A is top, G is bottom). 77% missing — only 1st class cabins recorded well."),
    ("Embarked",    "Port where the passenger boarded: S = Southampton (England), C = Cherbourg (France), Q = Queenstown (Ireland, now Cobh)."),
]

for col, meaning in cols_info:
    s = df[col]
    missing = s.isna().sum()
    unique  = s.nunique()
    if s.dtype in ['int64', 'float64']:
        sample = f"min={s.min()}, max={s.max()}, mean={s.mean():.1f}"
    else:
        top3 = s.dropna().value_counts().head(3).index.tolist()
        sample = f"top values: {top3}"
    print(f"\n  Column   : {col}")
    print(f"  Meaning  : {meaning}")
    print(f"  Missing  : {missing} ({missing/len(df)*100:.1f}%)   |   Unique: {unique}   |   {sample}")

print()
print("=" * 60)
print("TIME AND PLACE COVERAGE")
print("=" * 60)

embarked_counts = df['Embarked'].value_counts()
print(f"\nTime   : Single event — Titanic maiden voyage")
print(f"         Departed : 10 April 1912  (Southampton, England)")
print(f"         Sank     : 15 April 1912  (North Atlantic Ocean, ~41°N 50°W)")
print(f"         Duration : 5 days at sea before collision with iceberg")
print()
print(f"Places passengers boarded from:")
for port, code, country in [("Southampton","S","England"), ("Cherbourg","C","France"), ("Queenstown","Q","Ireland")]:
    n = embarked_counts.get(code, 0)
    print(f"  {code} = {port}, {country:10s}  →  {n} passengers  ({n/len(df)*100:.1f}%)")

print()
print("=" * 60)
print("3–5 QUESTIONS THIS TABLE CAN ANSWER")
print("=" * 60)
questions = [
    ("Q1", "Did sex determine survival?",
     "Compare survival rate of females vs males → test 'women and children first' policy."),
    ("Q2", "Did wealth (class) buy survival?",
     "Compare 1st vs 2nd vs 3rd class survival rates → did a higher fare mean a better chance?"),
    ("Q3", "Did age matter — were children prioritised?",
     "Compare survival across age bands (Child/Teen/Adult/Senior) → was there a 'children first' effect?"),
    ("Q4", "Did travelling with family help or hurt?",
     "Compare survival of alone passengers vs those with family → did company help or slow escape?"),
    ("Q5", "Which factor mattered most: sex, class or age?",
     "Use correlation, chi-square and logistic regression to rank the three main factors by impact."),
]
for qid, q, method in questions:
    print(f"\n  {qid}: {q}")
    print(f"       How: {method}")
