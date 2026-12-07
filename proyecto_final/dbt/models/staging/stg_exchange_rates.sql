select
    cast(rate_date as date) as rate_date,
    base_currency,
    quote_currency,
    cast(rate as decimal(18,6)) as rate
from {{ source('frankfurter', 'exchange_rates') }}
