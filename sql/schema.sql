CREATE TABLE IF NOT EXISTS dim_city (
    city_id    SERIAL PRIMARY KEY,
    city_name  TEXT NOT NULL UNIQUE,
    state      TEXT NOT NULL,
    latitude   NUMERIC(7,4) NOT NULL,
    longitude  NUMERIC(7,4) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id      INT PRIMARY KEY,          -- 20261203
    date         DATE NOT NULL UNIQUE,
    day_of_week  TEXT NOT NULL,
    month        SMALLINT NOT NULL,
    is_weekend   BOOLEAN NOT NULL,
    season       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_air_quality_hourly (
    city_id      INT NOT NULL REFERENCES dim_city(city_id),
    date_id      INT NOT NULL REFERENCES dim_date(date_id),
    hour         SMALLINT NOT NULL CHECK (hour BETWEEN 0 AND 23),
    pm2_5        NUMERIC(7,2),
    pm10         NUMERIC(7,2),
    temperature  NUMERIC(5,2),
    humidity     NUMERIC(5,2),
    wind_speed   NUMERIC(5,2),
    PRIMARY KEY (city_id, date_id, hour)
);

-- Fill dim_date for all of 2026 in one go
INSERT INTO dim_date
SELECT TO_CHAR(d, 'YYYYMMDD')::INT, d, TRIM(TO_CHAR(d, 'Day')),
       EXTRACT(MONTH FROM d), EXTRACT(ISODOW FROM d) IN (6, 7),
       CASE WHEN EXTRACT(MONTH FROM d) IN (12, 1, 2) THEN 'winter'
            WHEN EXTRACT(MONTH FROM d) IN (3, 4, 5)  THEN 'summer'
            WHEN EXTRACT(MONTH FROM d) IN (6, 7, 8, 9) THEN 'monsoon'
            ELSE 'post_monsoon' END
FROM generate_series('2026-01-01'::date, '2026-12-31', '1 day') AS d
ON CONFLICT (date_id) DO NOTHING;

INSERT INTO dim_city (city_name, state, latitude, longitude) VALUES
    ('delhi',     'Delhi',       28.61, 77.21),
    ('mumbai',    'Maharashtra', 19.08, 72.88),
    ('bengaluru', 'Karnataka',   12.97, 77.59),
    ('kolkata',   'West Bengal', 22.57, 88.36),
    ('chennai',   'Tamil Nadu',  13.08, 80.27)
ON CONFLICT (city_name) DO NOTHING;