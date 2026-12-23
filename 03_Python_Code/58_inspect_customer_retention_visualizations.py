
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CUSTOMER_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

files = [
    "customer_retention_risk_details.csv",
    "customer_retention_status_summary.csv",
    "customer_retention_value_analysis.csv",
    "customer_potential_churn_risk.csv",
    "top_20_customers_potential_churn_risk.csv",
]

print("\nCUSTOMER RETENTION OUTPUT INSPECTION")
print("=" * 75)

for filename in files:
    path = CUSTOMER_DIR / filename

    print(f"\nFILE: {filename}")
    print("-" * 75)

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print("\nColumn names:")
    for column in df.columns:
        print(f" - {column}")

    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

print("\nEXISTING VISUALIZATION FILES")
print("=" * 75)

for path in CUSTOMER_DIR.glob("*.png"):
    if "retention" in path.name.lower() or "churn" in path.name.lower():
        print(f"{path.name} | {path.stat().st_size:,} bytes")

print("\nINSPECTION COMPLETED")
