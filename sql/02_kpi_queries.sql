-- ============================================================
-- Q1. Network transaction volume and year-over-year growth
-- ============================================================
WITH yearly AS (
    SELECT substr(month,1,4) AS yr, SUM(txn_count) AS txns, SUM(txn_value_usd) AS value_usd
    FROM agent_monthly GROUP BY yr
)
SELECT yr, txns, ROUND(value_usd,0) AS value_usd,
       ROUND(100.0 * (txns - LAG(txns) OVER (ORDER BY yr)) / LAG(txns) OVER (ORDER BY yr), 2) AS yoy_growth_pct
FROM yearly ORDER BY yr;

-- ============================================================
-- Q2. Territory scorecard for the latest year (2024)
-- ============================================================
SELECT t.territory_name, t.area_type,
       COUNT(DISTINCT m.agent_id)                                   AS active_agents,
       SUM(m.txn_count)                                             AS txns_2024,
       ROUND(1.0 * SUM(m.txn_count) / COUNT(*), 0)                      AS txn_per_agent_month, -- one row per recorded agent-month
       ROUND(1000.0 * COUNT(DISTINCT m.agent_id) / t.population_k, 2)   AS agents_per_100k_pop,
       ROUND(AVG(m.stockout_days), 2)                               AS avg_stockout_days
FROM agent_monthly m
JOIN agents a      ON a.agent_id = m.agent_id
JOIN territories t ON t.territory_id = a.territory_id
WHERE m.month >= '2024-01-01'
GROUP BY t.territory_id ORDER BY txns_2024 DESC;

-- ============================================================
-- Q3. Agent performance tiers (quartiles) in 2024
-- ============================================================
WITH perf AS (
    SELECT agent_id, AVG(txn_count) AS avg_txn, SUM(txn_count) AS total_txn
    FROM agent_monthly WHERE month >= '2024-01-01' GROUP BY agent_id
), tiered AS (
    SELECT agent_id, avg_txn, total_txn, NTILE(4) OVER (ORDER BY avg_txn DESC) AS quartile FROM perf
)
SELECT quartile, COUNT(*) AS agents, ROUND(AVG(avg_txn),0) AS avg_monthly_txn,
       ROUND(100.0 * SUM(total_txn) / (SELECT SUM(total_txn) FROM perf), 1) AS share_of_volume_pct
FROM tiered GROUP BY quartile ORDER BY quartile;

-- ============================================================
-- Q4. Underperforming agents to review (bottom quartile, >12 months tenure)
-- ============================================================
WITH perf AS (
    SELECT m.agent_id, AVG(m.txn_count) AS avg_txn, AVG(m.stockout_days) AS stockout
    FROM agent_monthly m WHERE m.month >= '2024-01-01' GROUP BY m.agent_id
), tiered AS (SELECT *, NTILE(4) OVER (ORDER BY avg_txn DESC) AS q FROM perf)
SELECT a.agent_id, t.territory_name, a.agent_type, a.onboard_month,
       ROUND(avg_txn,0) AS avg_monthly_txn, ROUND(stockout,1) AS avg_stockout_days
FROM tiered p JOIN agents a USING(agent_id) JOIN territories t USING(territory_id)
WHERE q = 4 AND a.onboard_month <= '2023-01-01'
ORDER BY avg_txn LIMIT 25;

-- ============================================================
-- Q5. Stock-out impact: does running out of float cost transactions?
-- ============================================================
SELECT CASE WHEN stockout_days = 0 THEN '0 days'
            WHEN stockout_days <= 2 THEN '1-2 days'
            ELSE '3+ days' END AS stockout_band,
       COUNT(*) AS agent_months, ROUND(AVG(txn_count),0) AS avg_txn
FROM agent_monthly WHERE month >= '2024-01-01'
GROUP BY stockout_band ORDER BY MIN(stockout_days);

-- ============================================================
-- Q6. New-agent ramp-up curve (months since onboarding)
-- ============================================================
SELECT (CAST(substr(m.month,1,4) AS INT)*12 + CAST(substr(m.month,6,2) AS INT))
     - (CAST(substr(a.onboard_month,1,4) AS INT)*12 + CAST(substr(a.onboard_month,6,2) AS INT)) AS tenure_month,
       ROUND(AVG(m.txn_count),0) AS avg_txn
FROM agent_monthly m JOIN agents a USING(agent_id)
WHERE a.onboard_month > '2020-01-01'
GROUP BY tenure_month HAVING tenure_month <= 12 ORDER BY tenure_month;
