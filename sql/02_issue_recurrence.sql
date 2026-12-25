SELECT Issue,
       COUNT(*) AS complaint_count,
       COUNT(DISTINCT strftime(date_received, '%Y-%m')) AS months_with_complaints
FROM digital_wallet_2024_2025
GROUP BY Issue
ORDER BY complaint_count DESC, Issue ASC;
