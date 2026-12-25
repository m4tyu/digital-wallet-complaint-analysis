WITH monthly_counts AS (
    SELECT
        issue,
        company,
        DATE_TRUNC('month', date_received)::date AS complaint_month,
        COUNT(*) AS monthly_complaints
    FROM digital_wallet_2024_2025
    GROUP BY
        issue,
        company,
        DATE_TRUNC('month', date_received)::date
),
totals AS (
    SELECT
        *,
        SUM(monthly_complaints) OVER (
            PARTITION BY issue, company
        ) AS pair_total,
        COUNT(complaint_month) OVER (
            PARTITION BY issue, company
        ) AS pair_months_active,
        SUM(monthly_complaints) OVER (
            PARTITION BY issue
        ) AS issue_total,
        SUM(monthly_complaints) OVER (
            PARTITION BY complaint_month
        ) AS overall_monthly_complaints
    FROM monthly_counts
)
SELECT
    issue,
    company,
    complaint_month,
    monthly_complaints,
    pair_total,
    pair_months_active,
    issue_total,
    ROUND(
        100.0 * pair_total / NULLIF(issue_total, 0),
        2
    ) AS company_share_pct,
    overall_monthly_complaints
FROM totals
ORDER BY issue, company, complaint_month;
