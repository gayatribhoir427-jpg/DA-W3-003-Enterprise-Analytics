
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "02_Data_Cleaning"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading dataset...")

sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("\n" + "=" * 60)
print("EXACT DUPLICATE ANALYSIS")
print("=" * 60)

# Find all rows belonging to duplicate groups
duplicate_mask = df.duplicated(keep=False)
duplicates = df.loc[duplicate_mask].copy()

print("\nTotal dataset rows:", len(df))
print("Duplicate occurrences:", df.duplicated().sum())
print("Rows involved in duplicate groups:", len(duplicates))

# Count how often each complete row appears
duplicate_groups = (
    df.groupby(df.columns.tolist(), dropna=False)
    .size()
    .reset_index(name="Occurrence_Count")
)

duplicate_groups = duplicate_groups[
    duplicate_groups["Occurrence_Count"] > 1
].sort_values("Occurrence_Count", ascending=False)

print("\nNumber of duplicate groups:", len(duplicate_groups))

print("\nTop 10 most repeated transaction rows:")
print(duplicate_groups.head(10).to_string(index=False))

# Save investigation results
duplicates.to_csv(
    OUTPUT_DIR / "duplicate_rows_for_review.csv",
    index=False
)

duplicate_groups.to_csv(
    OUTPUT_DIR / "duplicate_groups_summary.csv",
    index=False
)

print("\nDuplicate investigation files saved.")

print("\n" + "=" * 60)
print("DUPLICATE ANALYSIS COMPLETED!")
print("=" * 60)