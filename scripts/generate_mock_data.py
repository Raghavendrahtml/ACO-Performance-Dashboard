import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker


fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def random_date(start_date, end_date):
    days_between = (end_date - start_date).days
    random_days = random.randint(0, days_between)
    return start_date + timedelta(days=random_days)


# -----------------------------
# 1. Providers
# -----------------------------
provider_groups = ["North Region ACO", "South Region ACO", "East Region ACO", "West Region ACO"]
regions = ["North", "South", "East", "West"]
specialties = ["Primary Care", "Cardiology", "Endocrinology", "Pulmonology", "Internal Medicine"]

providers = []
for i in range(1, 26):
    providers.append({
        "provider_id": f"P{i:03d}",
        "provider_name": fake.name(),
        "provider_group": random.choice(provider_groups),
        "region": random.choice(regions),
        "specialty": random.choice(specialties),
        "active_status": random.choice(["Active", "Active", "Active", "Inactive"])
    })

providers_df = pd.DataFrame(providers)


# -----------------------------
# 2. Patients
# -----------------------------
risk_levels = ["Low", "Medium", "High"]
genders = ["Male", "Female"]

patients = []
for i in range(1, 501):
    provider = providers_df.sample(1).iloc[0]
    patients.append({
        "patient_id": f"PT{i:04d}",
        "patient_name": fake.name(),
        "age": random.randint(18, 90),
        "gender": random.choice(genders),
        "risk_level": random.choices(risk_levels, weights=[45, 35, 20])[0],
        "assigned_provider_id": provider["provider_id"]
    })

patients_df = pd.DataFrame(patients)


# -----------------------------
# 3. Claims
# -----------------------------
diagnosis_categories = [
    "Diabetes",
    "Hypertension",
    "Cardiac",
    "Respiratory",
    "Preventive Care",
    "Orthopedic",
    "General Visit"
]

claim_statuses = ["Paid", "Denied", "Pending"]
start_date = datetime(2025, 1, 1)
end_date = datetime(2025, 12, 31)

claims = []
for i in range(1, 2001):
    patient = patients_df.sample(1).iloc[0]
    provider_id = patient["assigned_provider_id"]

    diagnosis = random.choice(diagnosis_categories)

    if diagnosis in ["Cardiac", "Respiratory"]:
        amount = round(random.uniform(800, 5000), 2)
    elif diagnosis in ["Diabetes", "Hypertension"]:
        amount = round(random.uniform(300, 2500), 2)
    else:
        amount = round(random.uniform(100, 1200), 2)

    claims.append({
        "claim_id": f"C{i:05d}",
        "patient_id": patient["patient_id"],
        "provider_id": provider_id,
        "claim_date": random_date(start_date, end_date).date(),
        "claim_amount": amount,
        "diagnosis_category": diagnosis,
        "claim_status": random.choices(claim_statuses, weights=[80, 10, 10])[0]
    })

claims_df = pd.DataFrame(claims)


# -----------------------------
# 4. Claim Lines
# -----------------------------
service_codes = {
    "OV001": "Office Visit",
    "LAB010": "Lab Test",
    "IMG020": "Imaging",
    "RX030": "Medication Review",
    "CM040": "Care Management",
    "ER050": "Emergency Service"
}

claim_lines = []
line_counter = 1

for _, claim in claims_df.iterrows():
    num_lines = random.randint(1, 4)
    remaining_amount = claim["claim_amount"]

    for line_num in range(num_lines):
        code = random.choice(list(service_codes.keys()))

        if line_num == num_lines - 1:
            line_amount = round(remaining_amount, 2)
        else:
            line_amount = round(random.uniform(20, remaining_amount / max(1, num_lines)), 2)
            remaining_amount -= line_amount

        claim_lines.append({
            "claim_line_id": f"CL{line_counter:06d}",
            "claim_id": claim["claim_id"],
            "service_code": code,
            "service_description": service_codes[code],
            "line_amount": max(line_amount, 5),
            "service_date": claim["claim_date"]
        })

        line_counter += 1

claim_lines_df = pd.DataFrame(claim_lines)


# -----------------------------
# 5. Care Followups
# -----------------------------
followup_statuses = ["Completed", "Pending", "Overdue"]
care_gap_types = [
    "Annual Wellness Visit",
    "Diabetes A1C Test",
    "Blood Pressure Follow-up",
    "Medication Adherence",
    "Post-Discharge Follow-up",
    "Preventive Screening"
]

consultants = [
    "Consultant A",
    "Consultant B",
    "Consultant C",
    "Consultant D",
    "Consultant E"
]

followups = []
for i in range(1, 1201):
    patient = patients_df.sample(1).iloc[0]
    provider_id = patient["assigned_provider_id"]
    status = random.choices(followup_statuses, weights=[65, 20, 15])[0]

    if status == "Completed":
        days_to_complete = random.randint(1, 14)
    elif status == "Pending":
        days_to_complete = None
    else:
        days_to_complete = random.randint(15, 45)

    followups.append({
        "followup_id": f"F{i:05d}",
        "patient_id": patient["patient_id"],
        "provider_id": provider_id,
        "consultant_name": random.choice(consultants),
        "followup_date": random_date(start_date, end_date).date(),
        "followup_status": status,
        "care_gap_type": random.choice(care_gap_types),
        "days_to_complete": days_to_complete
    })

followups_df = pd.DataFrame(followups)


# -----------------------------
# 6. Performance Targets
# -----------------------------
target_months = pd.date_range(start="2025-01-01", end="2025-12-01", freq="MS")

targets = []
for _, provider in providers_df.iterrows():
    for month in target_months:
        targets.append({
            "provider_id": provider["provider_id"],
            "target_month": month.date(),
            "target_followup_completion_rate": round(random.uniform(0.75, 0.90), 2),
            "target_claim_cost": round(random.uniform(45000, 90000), 2),
            "target_care_gap_closure_rate": round(random.uniform(0.70, 0.88), 2)
        })

targets_df = pd.DataFrame(targets)


# -----------------------------
# Save CSV files
# -----------------------------
providers_df.to_csv(os.path.join(OUTPUT_DIR, "providers.csv"), index=False)
patients_df.to_csv(os.path.join(OUTPUT_DIR, "patients.csv"), index=False)
claims_df.to_csv(os.path.join(OUTPUT_DIR, "claims.csv"), index=False)
claim_lines_df.to_csv(os.path.join(OUTPUT_DIR, "claim_lines.csv"), index=False)
followups_df.to_csv(os.path.join(OUTPUT_DIR, "care_followups.csv"), index=False)
targets_df.to_csv(os.path.join(OUTPUT_DIR, "performance_targets.csv"), index=False)

print("Mock healthcare dataset generated successfully.")
print(f"Files saved to: {OUTPUT_DIR}")
print(f"Providers: {len(providers_df)}")
print(f"Patients: {len(patients_df)}")
print(f"Claims: {len(claims_df)}")
print(f"Claim Lines: {len(claim_lines_df)}")
print(f"Care Followups: {len(followups_df)}")
print(f"Performance Targets: {len(targets_df)}")