
from pathlib import Path
import pandas as pd

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parents[1]

# Locate the original Excel dataset
DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

print("=" * 60)
print("ONLINE RETAIL II - DATASET INSPECTION")
print("=" * 60)

# Check whether the file exists
if not DATA_PATH.exists():
    print("ERROR: Dataset file not found!")
    print("Expected location:", DATA_PATH)
else:
    print("Dataset found successfully!")
    print("File:", DATA_PATH.name)

    # Read the workbook's sheet names
    excel_file = pd.ExcelFile(DATA_PATH)

    print("\nWORKSHEETS:")
    print(excel_file.sheet_names)

    # Inspect only the first 5 rows of each worksheet
    for sheet in excel_file.sheet_names:
        print("\n" + "=" * 60)
        print("WORKSHEET:", sheet)
        print("=" * 60)

        df = pd.read_excel(
            excel_file,
            sheet_name=sheet,
            nrows=5
        )

        print("\nCOLUMN NAMES:")
        print(df.columns.tolist())

        print("\nFIRST 5 RECORDS:")
        print(df.to_string(index=False))

        print("\nDATA TYPES:")
        print(df.dtypes)

    print("\n" + "=" * 60)
    print("DATASET INSPECTION COMPLETED!")
    print("=" * 60)