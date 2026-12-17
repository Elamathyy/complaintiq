WITH m AS (SELECT date_trunc('month',date_received) AS month,COUNT(*) AS total FROM complaints GROUP BY 1)
SELECT month,total,total-LAG(total) OVER (ORDER BY month) AS change FROM m ORDER BY month;
SELECT company,COUNT(*) AS total,ROUND(100*AVG((timely='Yes')::int),2) AS timely_pct FROM complaints GROUP BY company HAVING COUNT(*)>=100 ORDER BY timely_pct LIMIT 10;
WITH ranked AS (SELECT product,issue,COUNT(*) AS total, RANK() OVER (PARTITION BY product ORDER BY COUNT(*) DESC) AS rnk FROM complaints GROUP BY product,issue)
SELECT * FROM ranked WHERE rnk<=3 ORDER BY product,rnk;

-- Compare shares in like calendar quarters, preserving both denominators.
WITH annual AS (
  SELECT EXTRACT(YEAR FROM date_received) AS yr, product, COUNT(*) AS cases
  FROM complaints
  WHERE EXTRACT(QUARTER FROM date_received) = 1
    AND EXTRACT(YEAR FROM date_received) IN (2025, 2026)
  GROUP BY 1, 2
), mix AS (
  SELECT *, 100.0 * cases / SUM(cases) OVER (PARTITION BY yr) AS share
  FROM annual
)
SELECT product, yr, cases, ROUND(share, 2) AS pct,
       ROUND(share - LAG(share) OVER (PARTITION BY product ORDER BY yr), 2) AS shift_pp
FROM mix ORDER BY product, yr;
