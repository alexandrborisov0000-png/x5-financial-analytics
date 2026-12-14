-- Revenue by year
SELECT
    Year,
    Metric,
    Value
FROM financial_kpi
WHERE Metric = 'Revenue'
ORDER BY Year;

-- Revenue growth using CTE and LAG
WITH revenue_data AS (
    SELECT
        Year,
        Value AS Revenue,
        LAG(Value) OVER (ORDER BY Year) AS Previous_Revenue
    FROM financial_kpi
    WHERE Metric = 'Revenue'
)

SELECT
    Year,
    Revenue,
    Previous_Revenue,
    ROUND(
        (Revenue - Previous_Revenue) * 100.0 / Previous_Revenue,
        2
    ) AS Revenue_Growth_Percent
FROM revenue_data
ORDER BY Year;

-- Conditional aggregation and margins
SELECT
    Year,
    ROUND(MAX(CASE WHEN Metric = 'Revenue' THEN Value END), 0) AS Revenue,
    ROUND(MAX(CASE WHEN Metric = 'EBITDA' THEN Value END), 0) AS EBITDA,
    ROUND(MAX(CASE WHEN Metric = 'Net income' THEN Value END), 0) AS Net_Income,
    ROUND(
        MAX(CASE WHEN Metric = 'EBITDA' THEN Value END) * 100.0 /
        MAX(CASE WHEN Metric = 'Revenue' THEN Value END),
        2
    ) AS EBITDA_Margin_Percent,
    ROUND(
        MAX(CASE WHEN Metric = 'Net income' THEN Value END) * 100.0 /
        MAX(CASE WHEN Metric = 'Revenue' THEN Value END),
        2
    ) AS Net_Profit_Margin_Percent,
    MAX(CASE WHEN Metric = 'Net debt / EBITDA (IFRS 16)' THEN Value END)
        AS Net_Debt_to_EBITDA
FROM financial_kpi
GROUP BY Year
ORDER BY Year;

-- JOIN of KPI and calculated indicators
SELECT
    k.Year,
    k.Value AS Revenue,
    a."Net profit margin, %" AS Net_Profit_Margin,
    a."ROE, %" AS ROE,
    a."FCF" AS Free_Cash_Flow
FROM financial_kpi k
JOIN financial_analysis a
    ON k.Year = a.Year
WHERE k.Metric = 'Revenue'
ORDER BY k.Year;
