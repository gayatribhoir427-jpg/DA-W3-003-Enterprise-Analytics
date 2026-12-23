
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

df = pd.read_csv(file)

df["Product_Code"] = df["Product_Code"].astype(str)

codes = ["22423", "23843", "84077", "85099B",
         "85123A", "DOT", "M", "POST"]

selected = df[df["Product_Code"].isin(codes)].copy()

print("\nDIRECT PRODUCT SALES DIAGNOSTIC")
print("================================")

positive = selected[
    selected["Transaction_Value_Status"]
    == "Standard_Positive_Value"
]

cancellation = selected[
    selected["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value"
]

print("\nPositive sales by product:")
print(
    positive.groupby("Product_Code")["Line_Amount"]
    .agg(["count", "sum"])
    .to_string()
)

print("\nCancellation-indicator values by product:")
print(
    cancellation.groupby("Product_Code")["Line_Amount"]
    .agg(["count", "sum"])
    .to_string()
)

print("\nOverall positive sales for selected products:")
print(round(positive["Line_Amount"].sum(), 2))

print("\nSum of individual product positive sales:")
product_totals = (
    positive.groupby("Product_Code")["Line_Amount"].sum()
)

print(round(product_totals.sum(), 2))

print("\nRegency Cake Stand detailed checks:")
regency = selected[
    selected["Product_Code"] == "22423"
]

print("All records:", len(regency))
print("Positive status records:",
      (regency["Transaction_Value_Status"]
       == "Standard_Positive_Value").sum())
print("Positive line amount:",
      regency.loc[
          regency["Transaction_Value_Status"]
          == "Standard_Positive_Value",
          "Line_Amount"
      ].sum())

print("\nDIAGNOSTIC COMPLETED")