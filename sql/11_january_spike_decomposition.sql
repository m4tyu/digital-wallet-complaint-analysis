WITH breakdown AS (
    SELECT company, issue,
        COUNT(*) FILTER (WHERE date_received >= DATE '2024-12-01'
                          AND date_received < DATE '2025-01-01') AS dec_2024,
        COUNT(*) FILTER (WHERE date_received >= DATE '2025-01-01'
                          AND date_received < DATE '2025-02-01') AS jan_2025
    FROM digital_wallet_2024_2025
    WHERE date_received >= DATE '2024-12-01'
      AND date_received < DATE '2025-02-01'
    GROUP BY company, issue
)
SELECT company, issue, dec_2024, jan_2025,
       jan_2025 - dec_2024 AS net_change,
       ROUND(100.0 * (jan_2025 - dec_2024) / 2823, 2) AS share_of_net_increase_pct
FROM breakdown
ORDER BY net_change DESC, company, issue;