# Clase 7 - Ingenieria de Datos

## Maestria en Inteligencia Artificial - FP UNA

Autor: Cesar Alexis Ferreira Alonso

## Proyecto Maven Fuzzy Factory

Pipeline ELT:
MySQL -> Airbyte -> MotherDuck -> dbt -> Metabase.
Orquestacion mediante Prefect 3.

## Resultados

- 1.735.068 registros sincronizados.
- 6 tablas de origen.
- 3 modelos staging.
- 3 modelos marts.
- 12 pruebas genericas.
- 3 pruebas de dbt-expectations.
- 3 pruebas singulares personalizadas.
- 18 pruebas de calidad aprobadas.
- 6 modelos y 60 columnas documentadas.
- dbt build: PASS=24, WARN=0, ERROR=0.
- Prefect: pipeline ejecutado exitosamente.
- Metabase: 5 visualizaciones y 2 filtros funcionales.

## Dependencias

- dbt-core 1.12.8
- dbt-duckdb 1.11.1
- dbt-expectations 0.10.10
- dbt_date 0.21.0
- DuckDB 2.0.1

## Ejecucion

Configurar la variable de entorno
DBT_ENV_SECRET_MOTHERDUCK_TOKEN con un token valido.

Ejecutar desde la carpeta clase7:

    dbt deps --profiles-dir .
    dbt build --profiles-dir .
    dbt docs generate --profiles-dir .
    dbt docs serve --profiles-dir .

## Evidencia DAG

![DAG Clase 7](evidencias/09_DAG_Clase_7_dbt.png)

## Seguridad

Las credenciales y los archivos .env reales
no forman parte del repositorio.