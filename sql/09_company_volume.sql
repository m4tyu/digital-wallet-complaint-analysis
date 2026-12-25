SELECT
    company,
    COUNT(*) AS complaint_count
FROM digital_wallet_2024_2025
GROUP BY company
ORDER BY complaint_count DESC, company ASC;
