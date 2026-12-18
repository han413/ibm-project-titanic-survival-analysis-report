import pandas as pd
import csv

# 1. Detect encoding with chardet
try:
    import chardet
    with open("train.csv", "rb") as f:
        raw = f.read()
    enc = chardet.detect(raw)
    enc_name = enc["encoding"]
    enc_conf = enc["confidence"] * 100
except ImportError:
    enc_name = "utf-8 (chardet not installed)"
    enc_conf = 0.0

# 2. Sniff delimiter
with open("train.csv", "r", encoding="utf-8", errors="replace") as f:
    sample = f.read(2048)
dialect = csv.Sniffer().sniff(sample)
sep = dialect.delimiter

# 3. Load with pandas
df = pd.read_csv("train.csv", sep=sep, encoding="utf-8")

print("=" * 50)
print("FILE DETECTION")
print("=" * 50)
print(f"Encoding detected : {enc_name}  (confidence {enc_conf:.0f}%)")
print(f"Separator sniffed : {repr(sep)}")
print(f"Sheet name        : N/A — CSV files have no sheets")
print()

print("=" * 50)
print("LOAD RESULT")
print("=" * 50)
print(f"Shape             : {df.shape[0]} rows x {df.shape[1]} columns")
print(f"Columns           : {list(df.columns)}")
print()

print("=" * 50)
print("DTYPES")
print("=" * 50)
print(df.dtypes.to_string())
print()

print("=" * 50)
print("HEAD (3 rows)")
print("=" * 50)
print(df.head(3).to_string())
print()

print("=" * 50)
print("RECOMMENDED pd.read_csv() CALL")
print("=" * 50)
print(f"df = pd.read_csv('train.csv')  # sep='{sep}', encoding='{enc_name}'")
print("# All defaults work — no extra arguments needed!")
