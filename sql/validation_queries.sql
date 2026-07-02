DROP VIEW IF EXISTS vw_validation_missing_patient_in_claims;
DROP VIEW IF EXISTS vw_validation_missing_provider_in_claims;
DROP VIEW IF EXISTS vw_validation_duplicate_claim_lines;
DROP VIEW IF EXISTS vw_validation_claim_line_amount_mismatch;

CREATE VIEW vw_validation_missing_patient_in_claims AS
SELECT c.*
FROM claims c
LEFT JOIN patients p ON c.patient_id = p.patient_id
WHERE p.patient_id IS NULL;

CREATE VIEW vw_validation_missing_provider_in_claims AS
SELECT c.*
FROM claims c
LEFT JOIN providers p ON c.provider_id = p.provider_id
WHERE p.provider_id IS NULL;

CREATE VIEW vw_validation_duplicate_claim_lines AS
SELECT
    claim_line_id,
    COUNT(*) AS duplicate_count
FROM claim_lines
GROUP BY claim_line_id
HAVING COUNT(*) > 1;

CREATE VIEW vw_validation_claim_line_amount_mismatch AS
SELECT
    c.claim_id,
    c.claim_amount,
    ROUND(SUM(cl.line_amount), 2) AS total_line_amount,
    ROUND(c.claim_amount - SUM(cl.line_amount), 2) AS amount_difference
FROM claims c
JOIN claim_lines cl ON c.claim_id = cl.claim_id
GROUP BY c.claim_id, c.claim_amount
HAVING ABS(c.claim_amount - SUM(cl.line_amount)) > 1;