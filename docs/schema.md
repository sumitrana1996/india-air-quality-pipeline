# Data model: star schema

## Grain
One row in the fact table = **one city, one hour**.

## Tables

### fact_air_quality_hourly
| column       | type      | notes                    |
|--------------|-----------|--------------------------|
| city_id      | INT (FK)  | → dim_city               |
| date_id      | INT (FK)  | → dim_date, e.g. 20261203 |
| hour         | SMALLINT  | 0–23                     |
| pm2_5        | NUMERIC   | µg/m³                    |
| pm10         | NUMERIC   | µg/m³                    |
| temperature  | NUMERIC   | °C                       |
| humidity     | NUMERIC   | %                        |
| wind_speed   | NUMERIC   | km/h                     |
Primary key: (city_id, date_id, hour)

### dim_city
city_id (PK), city_name, state, latitude, longitude

### dim_date
date_id (PK), date, day_of_week, month, is_weekend, season

## Design questions
1. **Facts vs dimensions:** pm2_5, pm10, temperature, humidity and wind_speed are
   facts: numbers measured every hour that we aggregate (AVG, MAX).
   City and date attributes are dimensions: descriptive context we filter and group by.
2. **Adding Hyderabad:** only one new row in dim_city. No table structure changes.
   New fact rows arrive from the next pipeline run.
3. **Fact primary key:** (city_id, date_id, hour). One city can have only one
   reading per hour, so this combination is unique at our grain.