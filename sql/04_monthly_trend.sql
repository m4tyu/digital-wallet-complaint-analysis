SELECT
    DATE_TRUNC('month', date_received)::date AS complaint_month,
    COUNT(*) AS complaint_count
FROM digital_wallet_2024_2025
GROUP BY DATE_TRUNC('month', date_received)::date
ORDER BY complaint_month;
