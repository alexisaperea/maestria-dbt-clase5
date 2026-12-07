{{ config(materialized='table') }}

with orders as (
    select * from {{ ref('stg_orders') }}
),
sessions as (
    select * from {{ ref('stg_sessions') }}
),
products as (
    select * from {{ source('raw', 'products') }}
),
rates as (
    select * from {{ ref('stg_exchange_rates') }}
),
orders_fx as (
    select
        o.*,
        r.rate_date as fx_rate_date,
        r.rate as fx_rate_pyg,
        date_diff(
            'day', r.rate_date, cast(o.order_date as date)
        ) as fx_lag_days
    from orders o
    asof left join rates r
        on cast(o.order_date as date) >= r.rate_date
),
enriched as (
    select
        o.order_id,
        o.created_at,
        o.order_date,
        o.order_month,
        o.user_id,
        o.items_purchased,
        o.price_usd,
        o.cogs_usd,
        o.margin_usd,
        s.utm_source,
        s.utm_campaign,
        s.device_type,
        s.is_repeat_session,
        p.product_name as primary_product_name,
        case
            when o.price_usd >= 100 then 'High Value'
            when o.price_usd >= 50 then 'Medium Value'
            else 'Low Value'
        end as order_tier,
        o.fx_rate_date,
        o.fx_rate_pyg,
        o.fx_lag_days,
        cast(round(o.price_usd * o.fx_rate_pyg, 0) as bigint)
            as price_pyg,
        cast(round(o.cogs_usd * o.fx_rate_pyg, 0) as bigint)
            as cogs_pyg
    from orders_fx o
    left join sessions s
        on o.website_session_id = s.website_session_id
    left join products p
        on o.primary_product_id = p.product_id
)

select
    *,
    price_pyg - cogs_pyg as margin_pyg
from enriched
