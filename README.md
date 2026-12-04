# Clase 5 - Transformación de datos con dbt

## Datos académicos

- Estudiante: César Alexis Ferreira Alonso
- Maestría: Inteligencia Artificial y Análisis de Datos
- Institución: Facultad Politécnica - Universidad Nacional de Asunción
- Docente: Rodrigo Parra, M.Sc.
- Año: 2026

## 1. Objetivo

Implementar un proceso de transformación de datos mediante dbt, utilizando información extraída con Airbyte y almacenada en MotherDuck.

## 2. Herramientas utilizadas

- Airbyte
- MotherDuck
- Python 3.11.9
- dbt Core 1.12.7
- dbt-duckdb 1.11.1
- DuckDB 1.5.6
- Git y GitHub

## 3. Fuentes de datos

| Fuente | Tabla original |
|---|---|
| PokeAPI | _pokeapi_maestria |
| GitHub API | repositories |

Base de datos: `maestria_ia`

Esquema: `main`

Las fuentes están declaradas en `models/staging/_sources.yml`.

## 4. Modelos desarrollados

| Modelo | Capa | Materialización |
|---|---|---|
| stg_pokemon | Staging | Vista |
| stg_github | Staging | Vista |
| int_github | Intermediate | Vista |
| obt_github | Mart | Tabla |

La capa staging realiza la limpieza y normalización de los datos. La capa intermediate incorpora lógica de transformación y cálculo de popularidad. Finalmente, el modelo mart organiza los datos de GitHub en una One Big Table (OBT) para facilitar su análisis.

## 5. Gráfico de linaje (DAG)

El gráfico fue generado mediante dbt docs y representa las dependencias entre las fuentes y los modelos desarrollados.

![Gráfico de linaje dbt](DAG_Clase_5_dbt.png)

## 6. Ejecución del proyecto

Instalar las dependencias:

    pip install -r requirements.txt

Configurar el perfil local de dbt con acceso autorizado a MotherDuck. Las credenciales deben mantenerse fuera del repositorio.

Verificar la conexión:

    dbt debug

Ejecutar los modelos:

    dbt run --select stg_pokemon stg_github int_github obt_github

Generar la documentación:

    dbt docs generate
    dbt docs serve --port 8085

## 7. Resultados obtenidos

Validación realizada el 4 de diciembre de 2026.

- Conexión con MotherDuck: exitosa.
- Modelos ejecutados: 4.
- Modelos exitosos: 4.
- Advertencias: 0.
- Errores: 0.
- Tiempo de ejecución: 8,38 segundos.

Resultado:

    PASS=4 WARN=0 ERROR=0 SKIP=0 TOTAL=4

## 8. Problemas encontrados y soluciones

Durante la validación se presentó un error de resolución DNS en la conexión con MotherDuck. Se solucionó utilizando el resolvedor nativo de Windows mediante PowerShell:

    $env:GRPC_DNS_RESOLVER = "native"

Posteriormente, la conexión y la ejecución de los cuatro modelos finalizaron correctamente.

## 9. Conclusión

Se implementaron las tres capas de transformación requeridas, utilizando datos reales extraídos mediante Airbyte. El proyecto quedó versionado en GitHub, con sus fuentes configuradas, modelos funcionales y documentación de linaje.

Esta estructura permite continuar con las pruebas de calidad de datos correspondientes a la Clase 6.
