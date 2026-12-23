
import pandas as pd
from pathlib import Path

print("Loading deduplicated dataset...")

base = Path(__file__).resolve().parent.parent

input_file = base / "02_Cleaned_Datasets" / "online_retail_II_deduplicated.csv"
output_file = base / "02_Cleaned_Datasets" / "online_retail_II_description_recovered.csv"
audit_file = base / "06_Exploratory_Data_Analysis" / "02_Data_Cleaning" / "recovered_descriptions_audit.csv"
report_file = base / "06_Exploratory_Data_Analysis" / "02_Data_Cleaning" / "description_recovery_report.txt"

df = pd.read_csv(input_file)

# Find reliable descriptions: StockCodes with exactly one known description
known = df.dropna(subset=["Description"])

description_counts = known.groupby("StockCode")["Description"].nunique()
reliable_codes = description_counts[description_counts == 1].index

description_map = known.groupby("StockCode")["Description"].first()

# Identify missing descriptions that can be recovered
missing_mask = df["Description"].isna()
recovery_mask = missing_mask & df["StockCode"].isin(reliable_codes)

audit = df.loc[recovery_mask].copy()
audit["Recovered_Description"] = audit["StockCode"].map(description_map)

# Keep an audit of the proposed corrections
audit.to_csv(audit_file, index=False)

# Apply the proposed descriptions to a separate copy
cleaned = df.copy()
cleaned.loc[recovery_mask, "Description"] = cleaned.loc[recovery_mask, "StockCode"].map(description_map)

remaining_missing = cleaned["Description"].isna().sum()
recovered_count = int(recovery_mask.sum())

cleaned.to_csv(output_file, index=False)

report = f"""
DESCRIPTION RECOVERY REPORT
===========================

Original deduplicated rows: {len(df)}
Missing descriptions before recovery: {int(missing_mask.sum())}
Descriptions recovered: {recovered_count}
Missing descriptions after recovery: {int(remaining_missing)}

Recovery rule:
Descriptions were filled only when a StockCode had exactly
one distinct known description in the dataset.

Audit file:
{audit_file}

Cleaned output:
{output_file}

Original raw workbook and deduplicated dataset were not modified.
"""

report_file.write_text(report, encoding="utf-8")

print("\nDESCRIPTION RECOVERY RESULTS")
print("============================")
print(f"Original rows: {len(df)}")
print(f"Missing descriptions before: {int(missing_mask.sum())}")
print(f"Descriptions recovered: {recovered_count}")
print(f"Missing descriptions remaining: {int(remaining_missing)}")
print(f"\nCleaned dataset saved: {output_file}")
print(f"Audit file saved: {audit_file}")
print(f"Report saved: {report_file}")
print("\nDESCRIPTION RECOVERY COMPLETED!")