select
    c.city_id,
    cast(format_date('%Y%m%d', s.reading_date) as int64) as date_id,
    s.hour,
    s.pm2_5,
    s.pm10,
    s.temperature,
    s.humidity,
    s.wind_speed
from {{ ref('stg_air_weather') }} s
join {{ ref('dim_city') }} c using (city_name)