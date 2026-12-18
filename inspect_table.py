import pandas as pd
import numpy as np

df = pd.read_csv("train.csv")

print("=" * 60)
print("HEAD (first 5 rows)")
print("=" * 60)
print(df.head().to_string())

print()
print("=" * 60)
print("TAIL (last 5 rows)")
print("=" * 60)
print(df.tail().to_string())

print()
print("=" * 60)
print("SAMPLE (10 random rows)")
print("=" * 60)
np.random.seed(42)
print(df.sample(10).to_string())

print()
print("=" * 60)
print("SIZE SUMMARY")
print("=" * 60)
print(f"Rows    : {df.shape[0]}")
print(f"Columns : {df.shape[1]}")
print(f"Cells   : {df.shape[0] * df.shape[1]:,}")
print(f"Memory  : {df.memory_usage(deep=True).sum() / 1024:.1f} KB")

print()
print("=" * 60)
print("FILES IN DATASET")
print("=" * 60)
import os
for f in ["train.csv", "test.csv", "gender_submission.csv"]:
    if os.path.exists(f):
        tmp = pd.read_csv(f)
        size = os.path.getsize(f) / 1024
        print(f"  {f:<30} {tmp.shape[0]} rows x {tmp.shape[1]} cols   ({size:.1f} KB)")
        print(f"    Columns: {list(tmp.columns)}")
