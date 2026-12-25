SELECT issue, COUNT(*) AS complaint_count,
       COUNT(*) FILTER (WHERE timely_response = 'Yes') AS timely_count,
       COUNT(*) FILTER (WHERE timely_response = 'No') AS late_count,
       COUNT(*) - COUNT(*) FILTER (WHERE timely_response IN ('Yes', 'No')) AS unknown_count,
       ROUND(100.0 * COUNT(*) FILTER (WHERE timely_response = 'No') /
             NULLIF(COUNT(*) FILTER (WHERE timely_response IN ('Yes', 'No')), 0), 2)
             AS late_response_rate_pct
FROM digital_wallet_2024_2025
GROUP BY issue
ORDER BY late_count DESC, complaint_count DESC, issue;