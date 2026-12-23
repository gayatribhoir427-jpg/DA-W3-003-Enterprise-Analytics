
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CUSTOMER_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

file_path = CUSTOMER_DIR / "customer_retention_risk_details.csv"
df = pd.read_csv(file_path)

print("\nCUSTOMER PURCHASE CADENCE AUDIT")
print("=" * 75)

print(f"\nTotal customers: {len(df):,}")

# Expected interval distribution
expected = df["Expected_Purchase_Interval_Days"]

print("\n1. EXPECTED PURCHASE INTERVAL DISTRIBUTION")
print("-" * 75)
print(expected.describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90]).to_string())

thresholds = {
    "At or below 1 minute": 1 / 1440,
    "At or below 1 hour": 1 / 24,
    "At or below 1 day": 1,
    "At or below 7 days": 7,
    "At or below 30 days": 30,
}

print("\n2. CUSTOMERS WITH SHORT EXPECTED INTERVALS")
print("-" * 75)

for label, threshold in thresholds.items():
    count = (expected <= threshold).sum()
    percentage = count / len(df) * 100
    print(f"{label}: {count:,} ({percentage:.2f}%)")

# Compare median and average intervals
print("\n3. MEDIAN VS AVERAGE PURCHASE INTERVAL")
print("-" * 75)

print(
    df[
        [
            "Median_Purchase_Interval_Days",
            "Average_Purchase_Interval_Days",
            "Expected_Purchase_Interval_Days",
        ]
    ].describe().to_string()
)

# Inspect customers with the smallest expected intervals
print("\n4. 20 CUSTOMERS WITH SMALLEST EXPECTED INTERVALS")
print("-" * 75)

columns = [
    "Customer ID",
    "Total_Positive_Invoices",
    "Recency_Days",
    "Median_Purchase_Interval_Days",
    "Average_Purchase_Interval_Days",
    "Expected_Purchase_Interval_Days",
    "Purchase_Cadence_Multiple",
    "Retention_Status",
]

print(
    df.nsmallest(20, "Expected_Purchase_Interval_Days")[columns]
    .to_string(index=False)
)

# Retention status counts
print("\n5. RETENTION STATUS SUMMARY")
print("-" * 75)

summary_path = CUSTOMER_DIR / "customer_retention_status_summary.csv"
summary = pd.read_csv(summary_path)

print(summary.to_string(index=False))

print("\nCADENCE AUDIT COMPLETED")
