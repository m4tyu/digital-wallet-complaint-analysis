WITH response_counts AS (
    SELECT
        issue,
        company_response_to_consumer,
        COUNT(*) AS response_count
    FROM digital_wallet_2024_2025
    GROUP BY issue, company_response_to_consumer
),
totals AS (
    SELECT
        *,
        SUM(response_count) OVER (
            PARTITION BY issue
        ) AS issue_total
    FROM response_counts
)
SELECT
    issue,
    company_response_to_consumer,
    response_count,
    issue_total,
    ROUND(
        100.0 * response_count / NULLIF(issue_total, 0),
        2
    ) AS response_share_pct
FROM totals
ORDER BY issue, response_count DESC, company_response_to_consumer;
