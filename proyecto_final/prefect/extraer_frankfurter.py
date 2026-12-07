import os
import json
import urllib.request
import duckdb
from pathlib import Path
from datetime import date
from decimal import Decimal

proyecto = Path(__file__).resolve().parents[1]

url = (
    "https://api.frankfurter.dev/v2/rates"
    "?base=USD&quotes=PYG"
    "&from=2012-03-12&to=2015-03-19"
)

print("===== EXTRAYENDO FRANKFURTER =====")

with urllib.request.urlopen(url, timeout=60) as respuesta:
    contenido = respuesta.read()

datos = json.loads(contenido, parse_float=Decimal)

datos.sort(key=lambda r: r["date"])

fechas = [date.fromisoformat(r["date"]) for r in datos]

assert len(datos) == 779
assert len(fechas) == len(set(fechas))
assert fechas[0] == date(2012, 3, 12)
assert fechas[-1] == date(2015, 3, 19)

assert all(
    r["base"] == "USD"
    and r["quote"] == "PYG"
    and Decimal(str(r["rate"])).is_finite()
    and r["rate"] > 0
    for r in datos
)

(proyecto / "datos/frankfurter_usd_pyg.json").write_bytes(contenido)

print("Registros extraidos:", len(datos))
print("VALIDACION API: PASS")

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

print("===== CARGANDO EN MOTHERDUCK =====")

con.execute("BEGIN TRANSACTION")

try:
    con.execute("""
        CREATE OR REPLACE TABLE proyecto_final.main.exchange_rates AS
        SELECT
            CAST(unnest(?::VARCHAR[]) AS DATE) AS rate_date,
            unnest(?::VARCHAR[]) AS base_currency,
            unnest(?::VARCHAR[]) AS quote_currency,
            CAST(unnest(?::VARCHAR[]) AS DECIMAL(18,6)) AS rate
    """, [
        [r["date"] for r in datos],
        [r["base"] for r in datos],
        [r["quote"] for r in datos],
        [str(r["rate"]) for r in datos]
    ])

    resultado = con.execute("""
        SELECT
            COUNT(*),
            COUNT(DISTINCT rate_date),
            MIN(rate_date),
            MAX(rate_date),
            COUNT(*) FILTER (
                WHERE rate IS NULL OR rate <= 0
            )
        FROM proyecto_final.main.exchange_rates
    """).fetchone()

    total, unicos, primera, ultima, invalidos = resultado

    assert total == unicos == 779
    assert primera == fechas[0]
    assert ultima == fechas[-1]
    assert invalidos == 0

    con.execute("COMMIT")

except Exception:
    con.execute("ROLLBACK")
    raise

con.close()

evidencia = {
    "fuente": "Frankfurter API v2",
    "url": url,
    "tabla": "proyecto_final.main.exchange_rates",
    "registros": total,
    "fechas_unicas": unicos,
    "primera_fecha": str(primera),
    "ultima_fecha": str(ultima),
    "duplicados": total - unicos,
    "invalidos": invalidos,
    "estado": "PASS"
}

(proyecto / "auditoria/frankfurter_carga.json").write_text(
    json.dumps(evidencia, indent=2)
)

print("===== RESULTADO FINAL =====")
print(json.dumps(evidencia, indent=2))
print("CARGA FRANKFURTER: PASS")
