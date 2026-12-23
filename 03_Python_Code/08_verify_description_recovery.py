
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_deduplicated.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "02_Data_Cleaning"
)

print("Loading deduplicated dataset...")

df = pd.read_csv(DATA_PATH)

print("\nChecking product description consistency...")

# Exclude missing descriptions when checking known descriptions
known = df.dropna(subset=["Description"]).copy()

# Count distinct descriptions for each StockCode
description_counts = (
    known.groupby("StockCode")["Description"].nunique()
)

# Identify StockCodes having exactly one known description
reliable_codes = description_counts[
    description_counts == 1
].index

# Build a proposed description mapping
description_map = (
    known.groupby("StockCode")["Description"]
    .first()
)

# Select records with missing descriptions
missing = df[df["Description"].isna()].copy()

# Keep only potential recovery candidates
candidates = missing[
    missing["StockCode"].isin(reliable_codes)
].copy()

# Add proposed descriptions and evidence
candidates["Proposed_Description"] = (
    candidates["StockCode"].map(description_map)
)

candidates["Known_Description_Count"] = (
    candidates["StockCode"].map(description_counts)
)

print("\n" + "=" * 60)
print("DESCRIPTION RECOVERY VERIFICATION")
print("=" * 60)

print("Total missing descriptions:", len(missing))
print("Potential recovery candidates:", len(candidates))
print(
    "Candidates with a proposed description:",
    candidates["Proposed_Description"].notna().sum()
)

print("\nSample of 20 proposed matches:")
print(
    candidates[
        [
            "StockCode",
            "Description",
            "Proposed_Description",
            "Known_Description_Count"
        ]
    ].head(20).to_string(index=False)
)

# Save preview for manual review
preview_path = (
    OUTPUT_DIR / "description_recovery_preview.csv"
)

candidates.to_csv(preview_path, index=False)

print("\nPreview saved:", preview_path)

print("\n" + "=" * 60)
print("DESCRIPTION RECOVERY VERIFICATION COMPLETED!")
print("=" * 60)