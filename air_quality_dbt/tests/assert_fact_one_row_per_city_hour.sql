select city_id, date_id, hour, count(*) as n
from {{ ref('fact_air_quality_hourly') }}
group by 1, 2, 3
having count(*) > 1