DROP VIEW IF EXISTS vw_provider_performance;
DROP VIEW IF EXISTS vw_monthly_claim_trends;
DROP VIEW IF EXISTS vw_care_management_scorecard;
DROP VIEW IF EXISTS vw_provider_stack_rank;
DROP VIEW IF EXISTS vw_claims_by_diagnosis;

CREATE VIEW vw_provider_performance AS
WITH claim_summary AS (
    SELECT
        provider_id,
        COUNT(claim_id) AS total_claims,
        SUM(claim_amount) AS total_claim_cost,
        AVG(claim_amount) AS avg_claim_cost
    FROM claims
    GROUP BY provider_id
),
followup_summary AS (
    SELECT
        provider_id,
        COUNT(followup_id) AS total_followups,
        SUM(CASE WHEN followup_status = 'Completed' THEN 1 ELSE 0 END) AS completed_followups,
        SUM(CASE WHEN followup_status = 'Pending' THEN 1 ELSE 0 END) AS pending_followups,
        SUM(CASE WHEN followup_status = 'Overdue' THEN 1 ELSE 0 END) AS overdue_followups
    FROM care_followups
    GROUP BY provider_id
)
SELECT
    p.provider_id,
    p.provider_name,
    p.provider_group,
    p.region,
    p.specialty,
    COALESCE(c.total_claims, 0) AS total_claims,
    ROUND(COALESCE(c.total_claim_cost, 0), 2) AS total_claim_cost,
    ROUND(COALESCE(c.avg_claim_cost, 0), 2) AS avg_claim_cost,
    COALESCE(f.total_followups, 0) AS total_followups,
    COALESCE(f.completed_followups, 0) AS completed_followups,
    COALESCE(f.pending_followups, 0) AS pending_followups,
    COALESCE(f.overdue_followups, 0) AS overdue_followups,
    ROUND(
        CAST(COALESCE(f.completed_followups, 0) AS REAL) / 
        NULLIF(f.total_followups, 0), 
        4
    ) AS followup_completion_rate
FROM providers p
LEFT JOIN claim_summary c ON p.provider_id = c.provider_id
LEFT JOIN followup_summary f ON p.provider_id = f.provider_id;

CREATE VIEW vw_monthly_claim_trends AS
SELECT
    strftime('%Y-%m', claim_date) AS claim_month,
    COUNT(claim_id) AS total_claims,
    ROUND(SUM(claim_amount), 2) AS total_claim_cost,
    ROUND(AVG(claim_amount), 2) AS avg_claim_cost
FROM claims
GROUP BY strftime('%Y-%m', claim_date)
ORDER BY claim_month;

CREATE VIEW vw_care_management_scorecard AS
SELECT
    consultant_name,
    COUNT(followup_id) AS total_followups,
    SUM(CASE WHEN followup_status = 'Completed' THEN 1 ELSE 0 END) AS completed_followups,
    SUM(CASE WHEN followup_status = 'Pending' THEN 1 ELSE 0 END) AS pending_followups,
    SUM(CASE WHEN followup_status = 'Overdue' THEN 1 ELSE 0 END) AS overdue_followups,
    ROUND(
        CAST(SUM(CASE WHEN followup_status = 'Completed' THEN 1 ELSE 0 END) AS REAL) /
        COUNT(followup_id),
        4
    ) AS completion_rate,
    ROUND(AVG(days_to_complete), 2) AS avg_days_to_complete
FROM care_followups
GROUP BY consultant_name;

CREATE VIEW vw_provider_stack_rank AS
SELECT
    provider_id,
    provider_name,
    provider_group,
    region,
    total_claims,
    total_claim_cost,
    total_followups,
    completed_followups,
    followup_completion_rate,
    RANK() OVER (
        ORDER BY followup_completion_rate DESC, total_claim_cost ASC
    ) AS provider_rank
FROM vw_provider_performance;

CREATE VIEW vw_claims_by_diagnosis AS
SELECT
    diagnosis_category,
    COUNT(claim_id) AS total_claims,
    ROUND(SUM(claim_amount), 2) AS total_claim_cost,
    ROUND(AVG(claim_amount), 2) AS avg_claim_cost
FROM claims
GROUP BY diagnosis_category
ORDER BY total_claim_cost DESC;