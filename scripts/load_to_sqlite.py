import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
DB_PATH = os.path.join(DATA_DIR, "aco_performance.db")
SQL_SCHEMA_PATH = os.path.join(BASE_DIR, "sql", "create_tables.sql")

tables = {
    "providers": "providers.csv",
    "patients": "patients.csv",
    "claims": "claims.csv",
    "claim_lines": "claim_lines.csv",
    "care_followups": "care_followups.csv",
    "performance_targets": "performance_targets.csv"
}

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    with open(SQL_SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema_sql = file.read()

    cursor.executescript(schema_sql)

    for table_name, file_name in tables.items():
        csv_path = os.path.join(DATA_DIR, file_name)
        df = pd.read_csv(csv_path)
        df.to_sql(table_name, conn, if_exists="append", index=False)
        print(f"Loaded {len(df)} rows into {table_name}")

    conn.commit()
    conn.close()

    print("\nSQLite database created successfully.")
    print(f"Database saved at: {DB_PATH}")

if __name__ == "__main__":
    main()