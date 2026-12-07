with items as (
    select * from {{ source('raw', 'order_items') }}
),
products as (
    select * from {{ source('raw', 'products') }}
)

select
    i.order_item_id,
    i.order_id,
    i.product_id,
    p.product_name,
    i.is_primary_item = 1 as is_primary_item,
    i.price_usd,
    i.cogs_usd,
    i.price_usd - i.cogs_usd as margin_usd
from items i
left join products p on i.product_id = p.product_id
