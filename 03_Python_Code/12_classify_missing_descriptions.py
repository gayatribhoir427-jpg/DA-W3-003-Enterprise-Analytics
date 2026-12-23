
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = base / "02_Cleaned_Datasets" / "online_retail_II_description_recovered.csv"

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_classified.csv"
)

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "missing_description_classification.csv"
)

print("Loading recovered dataset...")

df = pd.read_csv(input_file)

# Add a classification column without deleting records
df["Description_Quality_Status"] = "Available"

missing_mask = df["Description"].isna()

df.loc[
    missing_mask & (df["Price"] == 0),
    "Description_Quality_Status"
] = "Missing_Description_Zero_Price"

df.loc[
    missing_mask & (df["Price"] != 0),
    "Description_Quality_Status"
] = "Missing_Description_Other_Price"

# Save all records in a separate classified dataset
df.to_csv(output_file, index=False)

# Save only missing-description records as an audit file
df.loc[missing_mask].to_csv(audit_file, index=False)

print("\nCLASSIFICATION RESULTS")
print("======================")

print(df["Description_Quality_Status"].value_counts())

print(f"\nTotal records: {len(df)}")
print(f"Missing descriptions: {missing_mask.sum()}")

print(f"\nClassified dataset saved: {output_file}")
print(f"Audit file saved: {audit_file}")

print("\nCLASSIFICATION COMPLETED!")