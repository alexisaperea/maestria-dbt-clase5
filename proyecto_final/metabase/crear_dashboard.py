import urllib.request
import urllib.error
import json
import getpass
import copy
import uuid
from pathlib import Path
from decimal import Decimal

BASE = Path.home() / "PROYECTO_FINAL"
API = "http://127.0.0.1:3002/api"

with open("/dev/tty") as tty:
    print("Correo Metabase: ", end="", flush=True)
    correo = tty.readline().strip()

password = getpass.getpass("Contraseña Metabase: ")
sesion = None

def api(endpoint, datos=None, metodo=None):
    headers = {"Content-Type": "application/json"}

    if sesion:
        headers["X-Metabase-Session"] = sesion

    req = urllib.request.Request(
        API + endpoint,
        data=json.dumps(datos).encode()
            if datos is not None else None,
        headers=headers,
        method=metodo
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            contenido = r.read()
            return json.loads(contenido) if contenido else None
    except urllib.error.HTTPError as e:
        print("ERROR API:", endpoint, e.code)
        raise SystemExit("Operacion detenida. Revisar resultado.")

sesion = api("/session", {
    "username": correo,
    "password": password
})["id"]

del password

print("AUTENTICACION: PASS", flush=True)

plantilla = api("/card/45")

assert plantilla["collection_id"] == 5
assert plantilla["database_id"] == 3
assert plantilla["name"] == "01 - Ingresos totales USD"

assert api("/collection/5")["name"] == \
    "Proyecto Final Integrador"

assert api("/database/3")["name"] == \
    "Proyecto Final - Ecommerce Multimoneda"

print("AISLAMIENTO PROYECTO FINAL: PASS")

metadata = api("/database/3/metadata")

tabla_fx = next(
    t for t in metadata["tables"]
    if t["name"].lower() == "stg_exchange_rates"
    and t["schema"].lower() == "main_staging"
)

campo_fx = next(
    f["id"] for f in tabla_fx["fields"]
    if f["name"].lower() == "rate_date"
)

print("Campo fecha Frankfurter:", campo_fx)

filtros = """
WHERE 1 = 1
[[AND {{fecha}}]]
[[AND {{canal}}]]
[[AND {{producto}}]]
"""

tabla = "main_marts.obt_orders_enriched"

def consulta(select, final=""):
    return f"SELECT {select}\nFROM {tabla}\n{filtros}\n{final}"

def nuevo_id():
    return str(uuid.uuid4())

def configuracion(sql, solo_fecha=False):
    dq = copy.deepcopy(plantilla["dataset_query"])
    etapa = dq["stages"][0]
    etapa["native"] = sql

    tags = etapa["template-tags"]
    parametros = copy.deepcopy(plantilla["parameters"])

    if solo_fecha:
        tags = [t for t in tags if t["name"] == "fecha"]
        parametros = [
            p for p in parametros if p["slug"] == "fecha"
        ]

    for tag in tags:
        identificador = nuevo_id()
        tag["id"] = identificador

        tag["dimension"][1]["lib/uuid"] = nuevo_id()

        if solo_fecha:
            tag["dimension"][2] = campo_fx

        for p in parametros:
            if p["slug"] == tag["name"]:
                p["id"] = identificador

    etapa["template-tags"] = tags

    return dq, parametros

def grafico(dimension, metrica):
    return {
        "graph.dimensions": [dimension],
        "graph.metrics": [metrica]
    }

especificaciones = [
    (
        "02 - Ingresos totales PYG",
        "scalar",
        consulta("SUM(price_pyg) AS ingresos_pyg"),
        {},
        False
    ),
    (
        "03 - Margen bruto PYG",
        "scalar",
        consulta("SUM(margin_pyg) AS margen_pyg"),
        {},
        False
    ),
    (
        "04 - Ingresos mensuales USD",
        "line",
        consulta(
            "CAST(order_month AS DATE) AS mes, "
            "SUM(price_usd) AS ingresos_usd",
            "GROUP BY 1 ORDER BY 1"
        ),
        grafico("mes", "ingresos_usd"),
        False
    ),
    (
        "05 - Ingresos mensuales PYG",
        "line",
        consulta(
            "CAST(order_month AS DATE) AS mes, "
            "SUM(price_pyg) AS ingresos_pyg",
            "GROUP BY 1 ORDER BY 1"
        ),
        grafico("mes", "ingresos_pyg"),
        False
    ),
    (
        "06 - Evolucion historica del dolar",
        "line",
        """
SELECT rate_date, rate AS usd_pyg
FROM main_staging.stg_exchange_rates
WHERE 1 = 1
[[AND {{fecha}}]]
ORDER BY rate_date
""",
        grafico("rate_date", "usd_pyg"),
        True
    ),
    (
        "07 - Ingresos por producto PYG",
        "bar",
        consulta(
            "primary_product_name AS producto, "
            "SUM(price_pyg) AS ingresos_pyg",
            "GROUP BY 1 ORDER BY 2 DESC"
        ),
        grafico("producto", "ingresos_pyg"),
        False
    ),
    (
        "08 - Rendimiento comercial por canal",
        "table",
        consulta(
            "utm_source AS canal, "
            "COUNT(*) AS ordenes, "
            "SUM(price_usd) AS ingresos_usd, "
            "SUM(price_pyg) AS ingresos_pyg, "
            "SUM(margin_pyg) AS margen_pyg",
            "GROUP BY 1 ORDER BY 4 DESC"
        ),
        {},
        False
    )
]

print("===== CREANDO VISUALIZACIONES =====")

preguntas = api("/card")
cards = [plantilla]

for nombre, display, sql, settings, solo_fecha in especificaciones:

    existentes = [
        p for p in preguntas
        if p["name"] == nombre
        and p.get("collection_id") == 5
        and not p.get("archived")
    ]

    assert len(existentes) <= 1

    dq, parametros = configuracion(sql, solo_fecha)

    if existentes:
        card = api(f"/card/{existentes[0]['id']}")

        assert card["database_id"] == 3
        assert card["display"] == display
        assert card["dataset_query"]["stages"][0]["native"].strip() == sql.strip()

        print("Recuperada:", nombre)
    else:
        card = api("/card", {
            "name": nombre,
            "description": "Proyecto Final Integrador - Ecommerce Multimoneda",
            "collection_id": 5,
            "type": "question",
            "display": display,
            "dataset_query": dq,
            "parameters": parametros,
            "visualization_settings": settings
        })

        card = api(f"/card/{card['id']}")

        print("Creada:", nombre)

    assert card["collection_id"] == 5
    assert card["database_id"] == 3

    cards.append(card)

print("===== EJECUTANDO LAS OCHO CONSULTAS =====")

resultados = []

for i, card in enumerate(cards):
    cid = card["id"]
    respuesta = api(f"/card/{cid}/query", {})

    assert respuesta["status"] == "completed", card["name"]

    filas = respuesta["data"]["rows"]

    assert filas, card["name"]

    if i < 3:
        esperado = [
            Decimal("1938509.75"),
            Decimal("8722079056"),
            Decimal("5473444312")
        ][i]

        assert Decimal(str(filas[0][0])) == esperado

    resultados.append({
        "card_id": cid,
        "nombre": card["name"],
        "tipo": card["display"],
        "filas": len(filas),
        "primera_fila": filas[0],
        "estado": "PASS"
    })

    print(card["name"], "| Filas:", len(filas), "| PASS")

(BASE / "auditoria/metabase_consultas.json").write_text(
    json.dumps(resultados, indent=2, ensure_ascii=False)
)

print("===== CREANDO DASHBOARD =====")

nombre_dashboard = "Ecommerce - Inteligencia Comercial Multimoneda"

existentes = [
    d for d in api("/dashboard")
    if d["name"] == nombre_dashboard
    and d.get("collection_id") == 5
    and not d.get("archived")
]

assert len(existentes) <= 1

if existentes:
    dashboard = api(f"/dashboard/{existentes[0]['id']}")
    print("Dashboard existente recuperado.")
else:
    dashboard = api("/dashboard", {
        "name": nombre_dashboard,
        "collection_id": 5,
        "description": (
            "Proyecto Final Integrador. "
            "Integracion MySQL y Frankfurter API."
        )
    })

did = dashboard["id"]

dashboard = api(f"/dashboard/{did}")

assert dashboard["collection_id"] == 5

parametros = [
    {
        "id": "fecha001",
        "name": "Fecha",
        "slug": "fecha",
        "type": "date/all-options",
        "sectionId": "date"
    },
    {
        "id": "canal001",
        "name": "Canal",
        "slug": "canal",
        "type": "string/=",
        "sectionId": "string",
        "isMultiSelect": True
    },
    {
        "id": "produ001",
        "name": "Producto",
        "slug": "producto",
        "type": "string/=",
        "sectionId": "string",
        "isMultiSelect": True
    }
]

posiciones = [
    (0, 0, 8, 4),
    (0, 8, 8, 4),
    (0, 16, 8, 4),
    (4, 0, 12, 7),
    (4, 12, 12, 7),
    (11, 0, 12, 7),
    (11, 12, 12, 7),
    (18, 0, 24, 7)
]

anteriores = {
    d["card_id"]: d["id"]
    for d in dashboard.get("dashcards", [])
}

assert set(anteriores).issubset(
    {c["id"] for c in cards}
), "Dashboard contiene tarjetas ajenas. No se modificara."

dashcards = []

for i, card in enumerate(cards):
    row, col, sx, sy = posiciones[i]

    disponibles = {
        p["slug"] for p in card["parameters"]
    }

    mappings = [
        {
            "parameter_id": p["id"],
            "card_id": card["id"],
            "target": [
                "dimension",
                ["template-tag", p["slug"]]
            ]
        }
        for p in parametros
        if p["slug"] in disponibles
    ]

    assert len(mappings) == (1 if i == 5 else 3)

    dashcards.append({
        "id": anteriores.get(card["id"], -(i + 1)),
        "card_id": card["id"],
        "row": row,
        "col": col,
        "size_x": sx,
        "size_y": sy,
        "parameter_mappings": mappings,
        "visualization_settings": {},
        "series": []
    })

api(f"/dashboard/{did}", {
    "parameters": parametros,
    "dashcards": dashcards
}, metodo="PUT")

final = api(f"/dashboard/{did}")

assert len(final["dashcards"]) == 8
assert len(final["parameters"]) == 3

assert {d["card_id"] for d in final["dashcards"]} == \
    {c["id"] for c in cards}

mapeos = sum(
    len(d.get("parameter_mappings", []))
    for d in final["dashcards"]
)

assert mapeos == 22

evidencia = {
    "dashboard_id": did,
    "nombre": nombre_dashboard,
    "collection_id": 5,
    "database_id": 3,
    "visualizaciones": resultados,
    "filtros": 3,
    "vinculaciones": mapeos,
    "url": f"http://localhost:3002/dashboard/{did}",
    "estado": "PASS"
}

(BASE / "auditoria/metabase_dashboard_final.json").write_text(
    json.dumps(evidencia, indent=2, ensure_ascii=False)
)

print("===== RESULTADO DEFINITIVO =====")
print("Visualizaciones: 8/8")
print("Consultas exitosas: 8/8")
print("Filtros configurados: 3")
print("Vinculaciones: 22")
print("Dashboard:", evidencia["url"])
print("METABASE PROYECTO FINAL: PASS")
