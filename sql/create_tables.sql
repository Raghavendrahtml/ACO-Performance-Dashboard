DROP TABLE IF EXISTS performance_targets;
DROP TABLE IF EXISTS care_followups;
DROP TABLE IF EXISTS claim_lines;
DROP TABLE IF EXISTS claims;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS providers;

CREATE TABLE providers (
    provider_id TEXT PRIMARY KEY,
    provider_name TEXT NOT NULL,
    provider_group TEXT,
    region TEXT,
    specialty TEXT,
    active_status TEXT
);

CREATE TABLE patients (
    patient_id TEXT PRIMARY KEY,
    patient_name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    risk_level TEXT,
    assigned_provider_id TEXT,
    FOREIGN KEY (assigned_provider_id) REFERENCES providers(provider_id)
);

CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    patient_id TEXT,
    provider_id TEXT,
    claim_date TEXT,
    claim_amount REAL,
    diagnosis_category TEXT,
    claim_status TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id)
);

CREATE TABLE claim_lines (
    claim_line_id TEXT PRIMARY KEY,
    claim_id TEXT,
    service_code TEXT,
    service_description TEXT,
    line_amount REAL,
    service_date TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id)
);

CREATE TABLE care_followups (
    followup_id TEXT PRIMARY KEY,
    patient_id TEXT,
    provider_id TEXT,
    consultant_name TEXT,
    followup_date TEXT,
    followup_status TEXT,
    care_gap_type TEXT,
    days_to_complete REAL,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id)
);

CREATE TABLE performance_targets (
    provider_id TEXT,
    target_month TEXT,
    target_followup_completion_rate REAL,
    target_claim_cost REAL,
    target_care_gap_closure_rate REAL,
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id)
);