select
    cast(format_date('%Y%m%d', d) as int64)      as date_id,
    d                                            as date,
    format_date('%A', d)                         as day_of_week,
    extract(month from d)                        as month,
    extract(dayofweek from d) in (1, 7)          as is_weekend,  -- BigQuery: 1=Sun, 7=Sat
    case
        when extract(month from d) in (12, 1, 2)    then 'winter'
        when extract(month from d) in (3, 4, 5)     then 'summer'
        when extract(month from d) in (6, 7, 8, 9)  then 'monsoon'
        else 'post_monsoon'
    end                                          as season
from unnest(generate_date_array('2026-01-01', '2026-12-31')) as d