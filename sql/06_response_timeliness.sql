WITH response_counts AS (
    SELECT
        issue,
        COUNT(*) AS total_complaints,
        COUNT(*) FILTER (
            WHERE timely_response = 'Yes'
        ) AS timely_count,
        COUNT(*) FILTER (
            WHERE timely_response = 'No'
        ) AS late_count
    FROM digital_wallet_2024_2025
    GROUP BY issue
)
SELECT
    issue,
    total_complaints,
    timely_count,
    late_count,
    total_complaints - timely_count - late_count AS unknown_count,
    ROUND(
        100.0 * timely_count / NULLIF(timely_count + late_count, 0),
        2
    ) AS timely_pct_known
FROM response_counts
ORDER BY timely_pct_known DESC NULLS LAST, issue;
