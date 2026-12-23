# Enterprise Customer Behaviour, Revenue Intelligence & Business Performance Analytics

An end-to-end data analytics project built using **Python, SQL (SQLite), and Power BI** to examine customer purchasing behaviour, revenue performance, product trends, and geographic sales patterns using the Online Retail II dataset.

> **Project ID:** DA-W3-003  
> **Dashboard:** Customer Behaviour & RFM Analysis  
> **Status:** Analysis and dashboard development completed; final repository review and documentation checks are in progress.

## Business objective

Turn a large, two-year retail transaction dataset into reliable business insights that can support decisions about customer retention, revenue concentration, product performance, and geographic performance.

The project follows an analytics workflow:

1. Inspect and understand the source data.
2. Clean and validate transaction records using Python.
3. Build a reusable SQLite database and analytical SQL views.
4. Analyse sales, customers, products, countries, and RFM segments.
5. Present key findings in an interactive Power BI dashboard.

## Dataset overview

The project uses the **Online Retail II** transaction dataset, covering transactions from **1 December 2009 to 9 December 2011**.

| Data preparation metric | Result |
|---|---:|
| Original transaction rows | 1,067,371 |
| Duplicate rows removed | 34,335 |
| Business-ready master rows | 1,033,036 |
| Master dataset columns | 30 |
| Countries represented | 43 |
| Raw distinct product descriptions/codes (project count) | 5,304 |
| Normalised product count used in analysis | 4,745 |

### Data quality notes

The cleaned master dataset was checked for duplicate records and missing values. The recorded audit found 1 missing invoice value, 1,301 missing descriptions, and 235,151 missing Customer IDs. Customer-level analysis therefore uses an eligible, identified-customer population rather than treating every transaction row as a known customer.

## Tools and technologies

- **Python:** data inspection, cleaning, transformation, and exploratory analysis
- **pandas / NumPy:** tabular data preparation and analysis
- **SQLite:** analytical database and business-query views
- **Power BI Desktop:** KPI cards, charts, and interactive slicers
- **Excel / CSV:** source and analytical data formats
- **Visual Studio Code:** development environment

## Key findings

### Overall transaction performance

| Metric | Result |
|---|---:|
| Positive sales | £20,476,634.02 |
| Cancellation value | -£1,462,424.18 |
| Bad-debt value | -£158,676.14 |
| Net transaction value | £18,855,533.70 |
| Distinct invoices in the master dataset | 53,628 |

### Customer behaviour

The transaction-based customer analysis uses **5,878 eligible customers** and **36,969 customer invoices**.

| Customer metric | Result |
|---|---:|
| Eligible customers | 5,878 |
| Repeat customers | 4,255 |
| One-time customers | 1,623 |
| Repeat customer rate | 72.39% |
| Share of customer sales from repeat customers | 96.78% |

Repeat customers account for most identified-customer sales, highlighting the importance of retention and repeat-purchase activity.

### Geographic performance

- The United Kingdom contributed **£17,410,569.69**, approximately **85.03%** of positive sales.
- The project includes country-level performance for 43 countries.

### High-value customers

| Customer ID | Positive sales |
|---|---:|
| 18102 | £580,987.04 |
| 14646 | £528,602.52 |

### RFM segmentation population note

The imported RFM segmentation output and donut visual show **5,942 distinct customers**. The transaction-based KPI cards use **5,878 eligible customers**. These totals are retained as separate populations in the project because their inclusion rules/source outputs are not yet fully reconciled. Do not assume they are interchangeable or add them together. The RFM visual includes segments such as Champions, Loyal Customers, Potential Loyalists, At Risk, Hibernating, Others, and New Customers.

## SQL analytics

A SQLite database was created with the `retail_transactions` table containing 1,033,036 rows and 30 columns. Four reusable analytical views were created:

- `vw_monthly_sales_performance`
- `vw_customer_sales_performance`
- `vw_product_sales_performance`
- `vw_country_sales_performance`

The views support recurring analysis of monthly trends, customer contribution, product performance, and country performance.

## Power BI dashboard

The **Customer Behaviour & RFM Analysis** report page contains:

- KPI cards for eligible customers, repeat customers, one-time customers, repeat customer rate, and customer invoices
- Top 10 customers by positive sales
- Customer distribution by RFM segment
- Repeat versus one-time customer comparison
- Country slicer
- Transaction year-month slicer

The country and month slicers were tested against the transaction-based visuals. The Top 10 customer sales values were checked against the project’s SQL analysis for the leading customers.

## Repository structure

The repository should contain source code, SQL scripts, documentation, and selected report screenshots. Keep large raw datasets, local database files, virtual environments, and personal/system files out of GitHub.

A suggested structure is:

```text
DA-W3-003_Enterprise_Analytics/
├── README.md
├── .gitignore
├── docs/
│   └── PROJECT_REPORT.md
├── 01_Raw_Datasets/              # keep local; do not commit raw source files
├── 02_Cleaned_Datasets/          # keep local or publish only approved samples
├── 03_Python_Analysis/           # Python scripts / notebooks
├── 04_SQL_Analysis/              # SQL scripts and view definitions
├── 06_Exploratory_Data_Analysis/ # analysis outputs and reports
└── 07_Power_BI_Dashboard/
    ├── 01_PowerBI_Files/         # PBIX can be shared separately if large
    └── screenshots/              # selected dashboard screenshots
```

Folder names above are a suggested GitHub-facing structure; retain the actual working folder names used in your local project.

## How to explore the project

1. Start with this README and `docs/PROJECT_REPORT.md`.
2. Review the Python cleaning and analysis scripts/notebooks.
3. Review the SQL schema, data-quality checks, and analytical views.
4. Open the Power BI report (provided separately or in the dashboard folder, depending on file size and repository hosting constraints).

## Responsible sharing checklist

Before publishing, make sure that the repository does **not** contain:

- Raw or cleaned customer-level transaction files unless redistribution is permitted and the data is appropriately anonymised.
- Local SQLite databases containing row-level transaction data.
- Virtual environments, cache folders, credentials, API keys, or personal paths.
- Screenshots that expose personal information or unrelated desktop content.

Include only files you are permitted to share. If the PBIX is too large for ordinary GitHub hosting, keep it in approved external storage and link to it from the README, or use Git LFS after checking its current limits and cost.


## 📊 Power BI Dashboard Preview

The project includes two interactive Power BI dashboard pages designed to analyse business performance and customer purchasing behaviour.

### 1. Executive Sales Overview

This dashboard presents key business KPIs, monthly positive sales trends, country-wise sales performance, and the top 10 products by positive sales.

![Executive Sales Overview](07_Power_BI_Dashboard/02_Dashboard_Screenshots/Executive_Sales_Overview.png)

### 2. Customer Behaviour & RFM Analysis

This dashboard explores customer purchasing patterns, repeat customer rates, one-time customers, top customers by sales, and RFM customer segmentation.

![Customer Behaviour and RFM Analysis](07_Power_BI_Dashboard/02_Dashboard_Screenshots/Customer_Behaviour_RFM_Analysis.png)

## 🚀 Project Highlights

- Analysed more than 1 million retail transaction records.
- Performed data cleaning and exploratory data analysis using Python.
- Used SQL for business queries and analytical views.
- Developed interactive Power BI dashboards.
- Identified repeat customer behaviour, revenue trends, and customer segments.

## 🛠️ Tools and Technologies

Python | Pandas | NumPy | SQL | SQLite | Power BI | DAX | Excel | GitHub

## Author

**Gayatri Bhoir**  
Aspiring Data Analyst | Python | SQL | Power BI

**Data Analytics Portfolio Project** 

**Project ID:** DA-W3-003

**Project:** Enterprise Customer Behaviour, Revenue Intelligence & Business Performance Analytics

- **LinkedIn:** https://www.linkedin.com/in/gayatri-bhoir-50737933a/
- **GitHub:** https://github.com/gayatribhoir427-jpg