
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "05_SQL_Scripts" / "enterprise_analytics.db"

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

print("=" * 75)
print("SQLITE TABLE STRUCTURE INSPECTION")
print("=" * 75)

# List tables
print("\n1. AVAILABLE TABLES")

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""")

for table in cursor.fetchall():
    print(table[0])

# Inspect table columns
print("\n2. TABLE COLUMN DETAILS")

cursor.execute("PRAGMA table_info(retail_transactions)")

columns = cursor.fetchall()

for column in columns:
    print(
        f"Column: {column[1]:35} "
        f"Data Type: {column[2]:15} "
        f"Not Null: {column[3]}"
    )

# Check row count
print("\n3. RECORD COUNT")

cursor.execute("SELECT COUNT(*) FROM retail_transactions")
print(f"Total records: {cursor.fetchone()[0]:,}")

connection.close()

print("\nDATABASE STRUCTURE INSPECTION COMPLETED")
print("=" * 75)
