with ventas as (
    select
        sum(total_sessions) as sesiones,
        sum(total_orders) as ordenes,
        sum(revenue) as ingresos
    from {{ ref('fct_daily_sales') }}
),
sesiones as (
    select count(*) as cantidad
    from {{ ref('stg_sessions') }}
),
ordenes as (
    select
        count(*) as cantidad,
        sum(price_usd) as ingresos
    from {{ ref('stg_orders') }}
)
select ventas.*
from ventas
cross join sesiones
cross join ordenes
where ventas.sesiones is distinct from sesiones.cantidad
   or ventas.ordenes is distinct from ordenes.cantidad
   or ventas.ingresos is distinct from ordenes.ingresos
