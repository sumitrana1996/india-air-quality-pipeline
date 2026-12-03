-- Reusable: daily average per city
CREATE OR REPLACE VIEW daily_city_pm25 AS
SELECT c.city_name, d.date, d.is_weekend, AVG(f.pm2_5) AS daily_avg
FROM fact_air_quality_hourly f
JOIN dim_city c USING (city_id)
JOIN dim_date d USING (date_id)
GROUP BY c.city_name, d.date, d.is_weekend;

-- Q1 City ranking
SELECT c.city_name, ROUND(AVG(f.pm2_5), 1) AS avg_pm25
FROM fact_air_quality_hourly f JOIN dim_city c USING (city_id)
GROUP BY c.city_name
ORDER BY avg_pm25 DESC;

-- Q2 Weekend vs weekday
SELECT city_name,
       ROUND(AVG(daily_avg) FILTER (WHERE is_weekend), 1)     AS weekend,
       ROUND(AVG(daily_avg) FILTER (WHERE NOT is_weekend), 1) AS weekday
FROM daily_city_pm25
GROUP BY city_name;

-- Q3 Worst hour of the day per city
WITH hourly AS (
    SELECT c.city_name, f.hour, AVG(f.pm2_5) AS avg_pm25,
           RANK() OVER (PARTITION BY c.city_name
                        ORDER BY AVG(f.pm2_5) DESC NULLS LAST) AS rnk
    FROM fact_air_quality_hourly f JOIN dim_city c USING (city_id)
    GROUP BY c.city_name, f.hour
)
SELECT city_name, hour, ROUND(avg_pm25, 1) AS avg_pm25
FROM hourly WHERE rnk = 1;

-- Q4 Delhi day-over-day change
SELECT date, ROUND(daily_avg, 1) AS pm25,
       ROUND(daily_avg - LAG(daily_avg) OVER (ORDER BY date), 1) AS change
FROM daily_city_pm25
WHERE city_name = 'delhi'
ORDER BY date;

-- Q5 7-day rolling average
SELECT city_name, date, ROUND(daily_avg, 1) AS pm25,
       ROUND(AVG(daily_avg) OVER (PARTITION BY city_name ORDER BY date
             ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 1) AS rolling_7d
FROM daily_city_pm25
ORDER BY city_name, date;

-- Q6 Unsafe days (CPCB daily limit: 60)
SELECT city_name,
       COUNT(*) FILTER (WHERE daily_avg > 60) AS unsafe_days,
       COUNT(*) AS total_days
FROM daily_city_pm25
GROUP BY city_name
ORDER BY unsafe_days DESC;