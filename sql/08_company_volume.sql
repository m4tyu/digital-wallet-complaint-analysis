SELECT
    ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, company ASC) AS rank,
    company,
    COUNT(*) AS complaint_count
FROM digital_wallet_2024_2025
GROUP BY company
ORDER BY complaint_count DESC, company ASC
LIMIT 5;
