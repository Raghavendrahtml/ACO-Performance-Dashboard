import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "processed", "aco_performance.db")

SQL_FILES = [
    os.path.join(BASE_DIR, "sql", "reporting_queries.sql"),
    os.path.join(BASE_DIR, "sql", "validation_queries.sql")
]

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for sql_file in SQL_FILES:
        with open(sql_file, "r", encoding="utf-8") as file:
            sql_script = file.read()

        cursor.executescript(sql_script)
        print(f"Executed: {sql_file}")

    conn.commit()
    conn.close()
    print("Reporting and validation views created successfully.")

if __name__ == "__main__":
    main()