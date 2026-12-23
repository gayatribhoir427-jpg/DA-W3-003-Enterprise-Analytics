
from pathlib import Path
import pandas as pd


# ============================================================
# CUSTOMER RETENTION DATA INSPECTION
# ============================================================

print("\nCUSTOMER RETENTION DATA INSPECTION")
print("=" * 75)


# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MASTER_FILE = (
    PROJECT_ROOT
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

CUSTOMER_DIR = (
    PROJECT_ROOT
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)


# ============================================================
# 2. VERIFY INPUT FILES
# ============================================================

print("\n1. VERIFYING IMPORTANT INPUT FILES")
print("-" * 75)

important_files = [
    MASTER_FILE,
    CUSTOMER_DIR / "customer_transaction_summary.csv",
    CUSTOMER_DIR / "customer_revenue_ranking.csv",
    CUSTOMER_DIR / "customer_revenue_concentration.csv",
    CUSTOMER_DIR / "customer_cancellation_to_sales_comparison.csv",
    CUSTOMER_DIR / "customer_cancellation_ratio_segments.csv",
    CUSTOMER_DIR / "customer_cancellation_invoice_details.csv",
]

for file_path in important_files:
    status = "FOUND" if file_path.exists() else "NOT FOUND"

    print(f"[{status}] {file_path.name}")


# ============================================================
# 3. INSPECT BUSINESS-READY MASTER DATASET
# ============================================================

print("\n2. INSPECTING BUSINESS-READY MASTER DATASET")
print("-" * 75)

if not MASTER_FILE.exists():
    raise FileNotFoundError(
        f"Master dataset not found: {MASTER_FILE}"
    )

master_preview = pd.read_csv(
    MASTER_FILE,
    nrows=5,
    low_memory=False
)

print("\nMaster dataset columns:")

for index, column in enumerate(master_preview.columns, start=1):
    print(f"{index}. {column}")

print("\nMaster dataset sample:")
print(master_preview.head(3).to_string(index=False))


# ============================================================
# 4. INSPECT ALL CUSTOMER ANALYSIS CSV FILES
# ============================================================

print("\n3. INSPECTING CUSTOMER ANALYSIS CSV FILES")
print("-" * 75)

if not CUSTOMER_DIR.exists():
    raise FileNotFoundError(
        f"Customer analysis folder not found: {CUSTOMER_DIR}"
    )

csv_files = sorted(CUSTOMER_DIR.glob("*.csv"))

print(f"\nCSV files found: {len(csv_files)}")

if not csv_files:
    raise FileNotFoundError(
        "No CSV files found in the Customer Analysis folder."
    )

inspection_results = []

for file_path in csv_files:

    print("\n" + "=" * 75)
    print(f"FILE: {file_path.name}")
    print("=" * 75)

    try:
        preview = pd.read_csv(
            file_path,
            nrows=5,
            low_memory=False
        )

        print(f"Columns: {len(preview.columns)}")

        print("\nColumn names:")

        for index, column in enumerate(
            preview.columns,
            start=1
        ):
            print(f"{index}. {column}")

        print("\nSample records:")
        print(preview.head(3).to_string(index=False))

        inspection_results.append({
            "File_Name": file_path.name,
            "Status": "READ_SUCCESSFULLY",
            "Column_Count": len(preview.columns),
            "Columns": " | ".join(
                str(column)
                for column in preview.columns
            )
        })

    except Exception as error:

        print(f"ERROR: {error}")

        inspection_results.append({
            "File_Name": file_path.name,
            "Status": f"ERROR: {error}",
            "Column_Count": 0,
            "Columns": ""
        })


# ============================================================
# 5. CHECK CUSTOMER RETENTION FEATURES
# ============================================================

print("\n4. CHECKING REQUIRED CUSTOMER RETENTION FEATURES")
print("-" * 75)

required_master_columns = [
    "Customer ID",
    "Invoice",
    "InvoiceDate",
    "Quantity",
    "Line_Amount",
    "Transaction_Value_Status",
    "Customer_Analysis_Eligible"
]

available_master_columns = set(master_preview.columns)

for column in required_master_columns:

    status = (
        "AVAILABLE"
        if column in available_master_columns
        else "MISSING"
    )

    print(f"[{status}] {column}")


# ============================================================
# 6. CHECK EXISTING RETENTION-RELATED OUTPUTS
# ============================================================

print("\n5. IDENTIFYING EXISTING RETENTION ANALYSIS FILES")
print("-" * 75)

retention_keywords = [
    "lifetime",
    "rfm",
    "cohort",
    "interval",
    "repeat",
    "frequency",
    "cancellation"
]

retention_files = [
    file_path.name
    for file_path in csv_files
    if any(
        keyword in file_path.name.lower()
        for keyword in retention_keywords
    )
]

if retention_files:

    for file_name in retention_files:
        print(f"[FOUND] {file_name}")

else:

    print("No retention-related CSV files identified.")


# ============================================================
# 7. SAVE INSPECTION REPORT
# ============================================================

print("\n6. SAVING DATA INSPECTION REPORT")
print("-" * 75)

inspection_df = pd.DataFrame(inspection_results)

report_file = (
    CUSTOMER_DIR
    / "customer_retention_data_inspection.csv"
)

inspection_df.to_csv(
    report_file,
    index=False
)

print(f"Inspection report saved: {report_file}")


# ============================================================
# 8. FINAL SUMMARY
# ============================================================

print("\nCUSTOMER RETENTION DATA INSPECTION COMPLETED")
print("=" * 75)

print(f"Customer analysis CSV files: {len(csv_files)}")

print(
    "Files successfully inspected: "
    f"{(inspection_df['Status'] == 'READ_SUCCESSFULLY').sum()}"
)

print(
    "Files with errors: "
    f"{(inspection_df['Status'] != 'READ_SUCCESSFULLY').sum()}"
)

print("\nNEXT STEP:")
print(
    "Review the available customer metrics before building "
    "the retention and churn risk analysis."
)