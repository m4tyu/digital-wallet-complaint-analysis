WITH grouped_counts AS (
    SELECT
        issue,
        company,
        COUNT(*) AS complaint_count,
        COUNT(
            DISTINCT DATE_TRUNC('month', date_received)
        ) AS months_active
    FROM digital_wallet_2024_2025
    GROUP BY issue, company
),
issue_totals AS (
    SELECT
        *,
        SUM(complaint_count) OVER (
            PARTITION BY issue
        ) AS issue_total
    FROM grouped_counts
)
SELECT
    issue,
    company,
    complaint_count,
    months_active,
    issue_total,
    ROUND(
        100.0 * complaint_count / NULLIF(issue_total, 0),
        2
    ) AS company_share_pct
FROM issue_totals
ORDER BY issue, complaint_count DESC, company;
