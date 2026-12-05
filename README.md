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

---

# Clase 6 - Calidad de datos y testing con dbt

## 10. Objetivo

Implementar controles de calidad de datos mediante pruebas genericas, dbt-expectations y pruebas personalizadas en SQL.

## 11. Dependencias instaladas

- dbt-expectations 0.10.9
- dbt_date 0.21.0

Las dependencias se encuentran declaradas en packages.yml y package-lock.yml.

Para instalarlas:

    dbt deps

## 12. Pruebas de calidad implementadas

| Tipo de prueba | Exigidas | Implementadas | Aprobadas |
|---|---:|---:|---:|
| Tests genericos | 5 | 11 | 11 |
| dbt-expectations | 3 | 3 | 3 |
| Singular tests | 2 | 2 | 2 |
| Total | 10 | 16 | 16 |

### Tests genericos

- unique
- not_null
- relationships
- accepted_values

### Tests de dbt-expectations

- Validacion de estrellas no negativas.
- Validacion del formato propietario/repositorio.
- Validacion de cantidad minima de registros.

### Singular tests

- assert_popularity_score.sql
- assert_popularity_level.sql

## 13. Documentacion de modelos y columnas

| Modelo | Columnas documentadas |
|---|---:|
| stg_pokemon | 3 |
| stg_github | 10 |
| int_github | 13 |
| obt_github | 12 |
| Total | 38 |

La documentacion y los tests genericos se encuentran en models/_quality.yml.

## 14. Validacion integral

Ejecutar:

    dbt deps
    dbt build

Resultado obtenido:

    PASS=20 WARN=0 ERROR=0 SKIP=0 TOTAL=20

- Modelos ejecutados correctamente: 4.
- Pruebas aprobadas: 16.
- Errores: 0.
- Advertencias: 0.
- Tiempo de ejecucion: 14,56 segundos.

Evidencia tecnica depurada:

[Evidencia de dbt build](Evidencia_dbt_build_Clase6.json)

## 15. Grafo de linaje actualizado

    dbt docs generate
    dbt docs serve --port 8085

![DAG Clase 6](DAG_Clase_6_dbt.png)

## 16. Conclusion

Se implementaron controles de calidad sobre los datos provenientes de PokeAPI y GitHub API, superando la cantidad minima de pruebas solicitadas. Los cuatro modelos y las dieciseis pruebas finalizaron correctamente mediante dbt build.

La documentacion de los cuatro modelos y sus 38 columnas facilita la comprension, trazabilidad y mantenimiento del proceso de transformacion de datos.

