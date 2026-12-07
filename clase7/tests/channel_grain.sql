select
    session_month,
    utm_source,
    utm_campaign,
    device_type
from {{ ref('fct_channel_performance') }}
group by 1, 2, 3, 4
having count(*) > 1
