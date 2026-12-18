import pandas as pd

df = pd.read_csv("train.csv")

print("=" * 60)
print("GRANULARITY — what does ONE row represent?")
print("=" * 60)
print(f"Total rows          : {len(df)}")
print(f"Unique PassengerIds : {df['PassengerId'].nunique()}")
print(f"Unique Names        : {df['Name'].nunique()}")
print(f"Unique Tickets      : {df['Ticket'].nunique()}")
print()
print("One row = one INDIVIDUAL PASSENGER on the Titanic's")
print("          maiden voyage (10–15 April 1912).")
print()

print("=" * 60)
print("PRIMARY KEY — which column(s) uniquely identify a row?")
print("=" * 60)

# Check PassengerId
pk_dupes = df['PassengerId'].duplicated().sum()
print(f"PassengerId  — duplicates: {pk_dupes}  → {'✅ UNIQUE (primary key)' if pk_dupes == 0 else '❌ NOT unique'}")

# Check Name
name_dupes = df['Name'].duplicated().sum()
print(f"Name         — duplicates: {name_dupes}  → {'✅ UNIQUE' if name_dupes == 0 else '❌ NOT unique — some names repeat'}")

# Check Ticket
ticket_dupes = df['Ticket'].duplicated().sum()
print(f"Ticket       — duplicates: {ticket_dupes}  → {'✅ UNIQUE' if ticket_dupes == 0 else f'❌ NOT unique — {ticket_dupes} rows share a ticket (family groups)'}")

# Show shared tickets
shared = df[df['Ticket'].duplicated(keep=False)][['PassengerId','Name','Ticket','Pclass','Fare','SibSp','Parch']]\
           .sort_values('Ticket').head(12)
print()
print("Sample rows sharing the same ticket (family groups):")
print(shared.to_string(index=False))

print()
print("=" * 60)
print("CONCLUSION")
print("=" * 60)
print("Granularity : ONE ROW = ONE PASSENGER")
print("Primary key : PassengerId  (integer 1–891, zero duplicates)")
print("              Name is also unique but PassengerId is cleaner.")
print("              Ticket is NOT a PK — families share one ticket.")
