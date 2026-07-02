import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "processed", "aco_performance.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "reporting")

os.makedirs(OUTPUT_DIR, exist_ok=True)

views = [
    "vw_provider_performance",
    "vw_monthly_claim_trends",
    "vw_care_management_scorecard",
    "vw_provider_stack_rank",
    "vw_claims_by_diagnosis",
    "vw_validation_missing_patient_in_claims",
    "vw_validation_missing_provider_in_claims",
    "vw_validation_duplicate_claim_lines",
    "vw_validation_claim_line_amount_mismatch"
]

def main():
    conn = sqlite3.connect(DB_PATH)

    for view in views:
        df = pd.read_sql_query(f"SELECT * FROM {view}", conn)
        output_path = os.path.join(OUTPUT_DIR, f"{view}.csv")
        df.to_csv(output_path, index=False)
        print(f"Exported {view}: {len(df)} rows")

    conn.close()
    print("\nAll reporting CSV files exported successfully.")
    print(f"Files saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()