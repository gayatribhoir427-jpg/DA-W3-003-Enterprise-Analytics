
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

FILES = [
    "customer_retention_risk_details.csv",
    "customer_retention_status_summary.csv",
    "customer_retention_value_analysis.csv",
    "top_20_customers_potential_churn_risk.csv",
]

print("\nCUSTOMER RETENTION VISUALIZATION DATA INSPECTION")
print("=" * 75)

for filename in FILES:
    file_path = DATA_DIR / filename

    print(f"\nFILE: {filename}")
    print("-" * 75)

    if not file_path.exists():
        print("ERROR: File not found.")
        continue

    df = pd.read_csv(file_path)

    print("Shape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

print("\nDATA INSPECTION COMPLETED")
print("=" * 75)