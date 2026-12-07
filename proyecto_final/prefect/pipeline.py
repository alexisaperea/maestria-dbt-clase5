import os
import json
import time
import subprocess
import urllib.request
import urllib.parse
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]

for linea in (BASE / "prefect/.env").read_text().splitlines():
    clave, sep, valor = linea.partition("=")
    if sep:
        os.environ[clave] = valor

from prefect import flow, task

API = os.environ["AIRBYTE_API_URL"].rstrip("/")
CONEXION = os.environ["AIRBYTE_CONNECTION_ID"]

def api(endpoint, datos=None, token=None):
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = "Bearer " + token

    solicitud = urllib.request.Request(
        API + endpoint,
        data=json.dumps(datos).encode() if datos is not None else None,
        headers=headers
    )

    with urllib.request.urlopen(solicitud, timeout=180) as r:
        return json.load(r)

def autenticar():
    return api("/applications/token", {
        "client_id": os.environ["AIRBYTE_CLIENT_ID"],
        "client_secret": os.environ["AIRBYTE_CLIENT_SECRET"],
        "grant-type": "client_credentials"
    })["access_token"]

@task(name="01 - Iniciar sincronizacion MySQL", retries=0)
def iniciar_mysql():
    token = autenticar()

    conexion = api("/connections/" + CONEXION, token=token)
    destino = api(
        "/destinations/" + conexion["destinationId"],
        token=token
    )

    assert destino["configuration"]["destination_path"] == "md:proyecto_final"
    assert CONEXION == "a3e940d3-f05b-4df1-b1ae-15c96d89f4b0"

    parametros = urllib.parse.urlencode({
        "connectionId": CONEXION,
        "jobType": "sync",
        "limit": 100
    })

    jobs = api("/jobs?" + parametros, token=token)["data"]

    assert not any(
        j["status"] in ("running", "pending", "queued", "incomplete")
        for j in jobs
    ), "Existe una sincronizacion activa."

    job = api("/jobs", {
        "connectionId": CONEXION,
        "jobType": "sync"
    }, token=token)

    print("Job Airbyte:", job["jobId"])

    return job["jobId"]

@task(name="02 - Verificar sincronizacion MySQL", retries=0)
def esperar_mysql(job_id):
    inicio = time.monotonic()

    while time.monotonic() - inicio < 1200:
        job = api(f"/jobs/{job_id}", token=autenticar())

        estado = job["status"]

        print("Job:", job_id, "| Estado:", estado,
              "| Registros:", job.get("rowsSynced", 0))

        (BASE / "auditoria/prefect_job_mysql.json").write_text(
            json.dumps(job, indent=2)
        )

        if estado == "succeeded":
            assert job["rowsSynced"] == 1735068
            return job_id

        if estado in ("failed", "cancelled", "canceled"):
            raise RuntimeError("Sincronizacion fallida")

        time.sleep(20)

    raise TimeoutError("Revisar estado del mismo Job Airbyte")

def ejecutar(comando, cwd=None):
    proceso = subprocess.Popen(
        comando,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    for linea in proceso.stdout:
        print(linea.rstrip())

    if proceso.wait() != 0:
        raise RuntimeError("Subproceso fallido")

@task(name="03 - Extraer y cargar Frankfurter", retries=0)
def cargar_frankfurter():
    ejecutar([
        os.environ["DBT_PYTHON"],
        str(BASE / "prefect/extraer_frankfurter.py")
    ])

@task(name="04 - Transformar y probar con dbt", retries=0)
def transformar_dbt():
    ejecutar([
        os.environ["DBT_EXECUTABLE"],
        "build",
        "--profiles-dir",
        os.environ["DBT_PROFILES_DIR"]
    ], cwd=os.environ["DBT_PROJECT_DIR"])

@task(name="05 - Validar resultados finales", retries=0)
def validar():
    ejecutar([
        os.environ["DBT_PYTHON"],
        str(BASE / "prefect/validar_resultados.py")
    ])

@flow(
    name="Proyecto Final - Ecommerce Multimoneda",
    log_prints=True
)
def pipeline():
    job_id = iniciar_mysql()
    esperar_mysql(job_id)
    cargar_frankfurter()
    transformar_dbt()
    validar()

    print("PIPELINE PROYECTO FINAL: PASS")

if __name__ == "__main__":
    pipeline()
