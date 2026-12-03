select
    city                      as city_name,
    time                      as reading_at,
    date(time)                as reading_date,
    extract(hour from time)   as hour,
    pm2_5,
    pm10,
    temperature_2m            as temperature,
    relative_humidity_2m      as humidity,
    wind_speed_10m            as wind_speed
from {{ source('raw', 'raw_air_weather') }}
where pm2_5 is not null