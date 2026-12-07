import os
import json
import duckdb
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parents[1]

print("===== VALIDACION FINAL DEL PIPELINE =====")

con = duckdb.connect(
    "md:proyecto_final",
    config={
        "motherduck_token":
        os.environ["DBT_ENV_SECRET_MOTHERDUCK_TOKEN"]
    }
)

assert con.execute(
    "SELECT current_database()"
).fetchone()[0] == "proyecto_final"

esperados = {
    "products": 4,
    "orders": 32313,
    "order_items": 40025,
    "order_item_refunds": 1731,
    "website_sessions": 472871,
    "website_pageviews": 1188124,
    "exchange_rates": 779
}

tablas = {}

print("===== VALIDANDO TABLAS DE ORIGEN =====")

for tabla, esperado in esperados.items():
    actual = con.execute(
        f'SELECT COUNT(*) FROM proyecto_final.main."{tabla}"'
    ).fetchone()[0]

    assert actual == esperado, f"Cantidad incorrecta: {tabla}"

    tablas[tabla] = actual
    print(f"{tabla}: {actual} | PASS")

print("===== VALIDANDO MODELO OBT =====")

cursor = con.execute("""
    SELECT
        COUNT(*) AS ordenes,
        COUNT(DISTINCT order_id) AS ordenes_unicas,
        SUM(price_usd) AS ingresos_usd,
        SUM(cogs_usd) AS costos_usd,
        SUM(margin_usd) AS margen_usd,
        SUM(price_pyg) AS ingresos_pyg,
        SUM(cogs_pyg) AS costos_pyg,
        SUM(margin_pyg) AS margen_pyg,
        MAX(fx_lag_days) AS desfase_maximo,
        COUNT(*) FILTER (
            WHERE fx_rate_date IS NULL
               OR fx_rate_pyg IS NULL
               OR fx_lag_days IS NULL
               OR price_pyg IS NULL
               OR cogs_pyg IS NULL
               OR margin_pyg IS NULL
        ) AS conversiones_incompletas,
        COUNT(*) FILTER (
            WHERE fx_rate_date > CAST(order_date AS DATE)
        ) AS cotizaciones_futuras,
        COUNT(*) FILTER (
            WHERE price_pyg IS DISTINCT FROM
                CAST(ROUND(price_usd * fx_rate_pyg, 0) AS BIGINT)
               OR cogs_pyg IS DISTINCT FROM
                CAST(ROUND(cogs_usd * fx_rate_pyg, 0) AS BIGINT)
               OR margin_pyg IS DISTINCT FROM price_pyg - cogs_pyg
        ) AS conversiones_incorrectas
    FROM proyecto_final.main_marts.obt_orders_enriched
""")

resultado = dict(zip(
    [c[0] for c in cursor.description],
    cursor.fetchone()
))

assert resultado["ordenes"] == 32313
assert resultado["ordenes_unicas"] == 32313
assert resultado["conversiones_incompletas"] == 0
assert resultado["conversiones_incorrectas"] == 0
assert resultado["cotizaciones_futuras"] == 0
assert resultado["desfase_maximo"] <= 3

original = con.execute("""
    SELECT
        COUNT(*),
        SUM(price_usd),
        SUM(cogs_usd),
        SUM(price_usd - cogs_usd)
    FROM proyecto_final.main.orders
""").fetchone()

assert original == (
    resultado["ordenes"],
    resultado["ingresos_usd"],
    resultado["costos_usd"],
    resultado["margen_usd"]
)

assert resultado["ingresos_pyg"] - resultado["costos_pyg"] == \
    resultado["margen_pyg"]

print("RECONCILIACION FINANCIERA: PASS")

incorrectas = con.execute("""
    SELECT COUNT(*)
    FROM proyecto_final.main_marts.obt_orders_enriched o
    ASOF LEFT JOIN proyecto_final.main.exchange_rates r
        ON CAST(o.order_date AS DATE) >= r.rate_date
    WHERE r.rate_date IS NULL
       OR o.fx_rate_date IS DISTINCT FROM r.rate_date
       OR o.fx_rate_pyg IS DISTINCT FROM r.rate
""").fetchone()[0]

assert incorrectas == 0

print("COTIZACIONES HISTORICAS: PASS")

con.close()

print("===== VALIDANDO RESULTADOS DBT =====")

ejecucion = json.loads(
    (BASE / "dbt/target/run_results.json").read_text()
)

estados = Counter(
    r["status"] for r in ejecucion["results"]
)

assert len(ejecucion["results"]) == 38
assert estados["success"] == 7
assert estados["pass"] == 31

print("Modelos aprobados:", estados["success"])
print("Tests aprobados:", estados["pass"])

evidencia = {
    "database": "proyecto_final",
    "fuentes": 2,
    "tablas": tablas,
    "registros_origen": sum(tablas.values()),
    "modelo_obt": resultado,
    "cotizaciones_incorrectas": incorrectas,
    "modelos_dbt": 7,
    "tests_dbt": 31,
    "estado": "PASS"
}

(BASE / "auditoria/validacion_pipeline_final.json").write_text(
    json.dumps(evidencia, indent=2, default=str)
)

print(json.dumps(evidencia, indent=2, default=str))
print("===== VALIDACION INTEGRAL: PASS =====")
