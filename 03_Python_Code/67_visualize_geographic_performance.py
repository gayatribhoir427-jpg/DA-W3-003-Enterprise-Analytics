
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("\n" + "=" * 75)
print("GEOGRAPHIC PERFORMANCE VISUALIZATION")
print("=" * 75)

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
    / "country_customer_performance_analysis.csv"
)

OUTPUT_DIR = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

df = pd.read_csv(INPUT_FILE)

print("\n1. DATA LOADED")
print("Countries:", len(df))

# --------------------------------------------------
# CHART 1: TOP 10 COUNTRIES BY POSITIVE SALES
# --------------------------------------------------

print("\n2. CREATING TOP 10 COUNTRY SALES CHART")

top10 = df.nlargest(10, "Positive_Sales").sort_values(
    "Positive_Sales"
)

plt.figure(figsize=(12, 7))
plt.barh(top10["Country"], top10["Positive_Sales"])
plt.title("Top 10 Countries by Positive Sales")
plt.xlabel("Positive Sales (£)")
plt.ylabel("Country")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_10_countries_positive_sales.png",
    dpi=300
)
plt.close()

print("Saved: top_10_countries_positive_sales.png")

# --------------------------------------------------
# CHART 2: SALES CONTRIBUTION
# --------------------------------------------------

print("\n3. CREATING COUNTRY SALES CONTRIBUTION CHART")

top10_contribution = df.nlargest(
    10, "Positive_Sales"
).sort_values("Sales_Contribution_Percent")

plt.figure(figsize=(12, 7))
plt.barh(
    top10_contribution["Country"],
    top10_contribution["Sales_Contribution_Percent"]
)
plt.title("Top 10 Countries – Positive Sales Contribution")
plt.xlabel("Contribution to Customer-Linked Positive Sales (%)")
plt.ylabel("Country")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_10_country_sales_contribution.png",
    dpi=300
)
plt.close()

print("Saved: top_10_country_sales_contribution.png")

# --------------------------------------------------
# CHART 3: CUSTOMER COUNT VS SALES
# --------------------------------------------------

print("\n4. CREATING CUSTOMER COUNT VS SALES SCATTER PLOT")

plt.figure(figsize=(11, 7))
plt.scatter(
    df["Unique_Customers"],
    df["Positive_Sales"],
    alpha=0.7
)

plt.title("Country-wise Customer Count vs Positive Sales")
plt.xlabel("Unique Customers")
plt.ylabel("Positive Sales (£)")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "country_customer_count_vs_sales.png",
    dpi=300
)
plt.close()

print("Saved: country_customer_count_vs_sales.png")

# --------------------------------------------------
# CHART 4: UK VS INTERNATIONAL
# --------------------------------------------------

print("\n5. CREATING UK VS INTERNATIONAL COMPARISON")

uk_sales = df.loc[
    df["Country"] == "United Kingdom",
    "Positive_Sales"
].sum()

international_sales = df.loc[
    df["Country"] != "United Kingdom",
    "Positive_Sales"
].sum()

market = pd.DataFrame({
    "Market": ["United Kingdom", "International"],
    "Positive_Sales": [uk_sales, international_sales]
})

market["Contribution_Percent"] = (
    market["Positive_Sales"]
    / market["Positive_Sales"].sum() * 100
)

plt.figure(figsize=(8, 7))
plt.pie(
    market["Positive_Sales"],
    labels=market["Market"],
    autopct="%1.2f%%",
    startangle=90
)
plt.title("UK vs International Customer-Linked Positive Sales")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "uk_vs_international_sales_distribution.png",
    dpi=300
)
plt.close()

print("Saved: uk_vs_international_sales_distribution.png")

# --------------------------------------------------
# FINAL VALIDATION
# --------------------------------------------------

print("\n6. VALIDATION")

chart_files = [
    "top_10_countries_positive_sales.png",
    "top_10_country_sales_contribution.png",
    "country_customer_count_vs_sales.png",
    "uk_vs_international_sales_distribution.png"
]

for file in chart_files:
    path = OUTPUT_DIR / file
    print(file, ":", "EXISTS" if path.exists() else "MISSING")

assert all(
    (OUTPUT_DIR / file).exists()
    for file in chart_files
)

print("\nAll 4 visualizations created successfully.")

print("\nGEOGRAPHIC PERFORMANCE VISUALIZATION COMPLETED")
print("=" * 75)
