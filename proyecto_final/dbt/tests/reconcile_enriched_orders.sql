with original as (
    select
        count(*) as cantidad,
        sum(price_usd) as ingresos,
        sum(margin_usd) as margen
    from {{ ref('stg_orders') }}
),
enriquecido as (
    select
        count(*) as cantidad,
        sum(price_usd) as ingresos,
        sum(margin_usd) as margen
    from {{ ref('obt_orders_enriched') }}
)
select enriquecido.*
from enriquecido
cross join original
where enriquecido.cantidad is distinct from original.cantidad
   or enriquecido.ingresos is distinct from original.ingresos
   or enriquecido.margen is distinct from original.margen
