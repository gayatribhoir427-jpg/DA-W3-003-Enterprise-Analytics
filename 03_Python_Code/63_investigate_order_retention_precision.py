from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
    / "customer_sales_difference_investigation.csv"
)

print("\nINVESTIGATING ORDER VS RETENTION SALES PRECISION")
print("=" * 80)

df = pd.read_csv(INPUT_FILE)

print("\n1. AVAILABLE COLUMNS")
print("-" * 80)
print(df.columns.tolist())

difference_column = "Order_vs_Retention_Difference"

if difference_column not in df.columns:
    raise ValueError(
        f"Required column not found: {difference_column}"
    )

df[difference_column] = pd.to_numeric(
    df[difference_column],
    errors="coerce"
)

print("\n2. DIFFERENCE SUMMARY")
print("-" * 80)

print("Customers compared:", len(df))

print(
    "Customers with non-zero difference:",
    (df[difference_column].abs() > 0.000000001).sum()
)

print(
    "Total signed difference: £"
    f"{df[difference_column].sum():.12f}"
)

print(
    "Total absolute difference: £"
    f"{df[difference_column].abs().sum():.12f}"
)

print(
    "Largest absolute customer difference: £"
    f"{df[difference_column].abs().max():.12f}"
)

print("\n3. CUSTOMERS WITH NON-ZERO DIFFERENCES")
print("-" * 80)

mismatches = df[
    df[difference_column].abs() > 0.000000001
].copy()

if mismatches.empty:
    print("No customer-level differences detected.")
else:
    print(
        mismatches.sort_values(
            difference_column,
            key=lambda values: values.abs(),
            ascending=False
        ).to_string(
            index=False,
            float_format=lambda value: f"{value:.12f}"
        )
    )

print("\nINVESTIGATION COMPLETED")
print("=" * 80)