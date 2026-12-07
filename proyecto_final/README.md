# Proyecto Final Integrador

## Inteligencia Comercial Multimoneda

Maestria en Inteligencia Artificial y Analisis de Datos
Facultad Politecnica - Universidad Nacional de Asuncion

Autor: Cesar Alexis Ferreira Alonso
Modulo: Ingenieria de Datos
Periodo: Diciembre de 2026

## Objetivo

Implementar un pipeline ELT automatizado para integrar
datos comerciales de ecommerce con cotizaciones
historicas USD/PYG.

## Arquitectura

- MySQL: fuente de datos comerciales.
- Airbyte: extraccion y carga de seis tablas.
- Frankfurter API v2: segunda fuente independiente.
- Python: extraccion y carga de cotizaciones.
- MotherDuck: almacenamiento analitico.
- dbt: transformacion y calidad de datos.
- Prefect: orquestacion del pipeline.
- Metabase: visualizacion y analisis comercial.
- Azure: infraestructura de ejecucion.

## Resultados verificados

| Indicador | Resultado |
|---|---:|
| Fuentes independientes | 2 |
| Tablas de origen | 7 |
| Registros MySQL | 1735068 |
| Cotizaciones Frankfurter | 779 |
| Total registros de origen | 1735847 |
| Ordenes integradas | 32313 |
| Modelos dbt | 7 |
| Columnas del OBT | 21 |
| Tests genericos | 20 |
| Tests dbt-expectations | 8 |
| Tests singulares | 3 |
| Total tests aprobados | 31 |
| Operaciones dbt build aprobadas | 38 |
| Errores dbt | 0 |
| Tareas Prefect completadas | 5 |
| Duracion del pipeline | 3m 50s |
| Visualizaciones Metabase | 8 |
| Filtros interactivos | 3 |

## Justificacion del modelo OBT

Se selecciono One Big Table por su simplicidad
para consultas analiticas y visualizaciones comerciales.

La granularidad es una fila por orden de compra.

El modelo integra ordenes, sesiones, productos
y cotizaciones historicas, evitando joins repetitivos
en las consultas del dashboard.

Las conversiones utilizan la ultima cotizacion
disponible anterior o igual a la fecha de la orden.

El desfase maximo observado fue de tres dias.
No existen ordenes duplicadas ni conversiones invalidas.

## Resultados financieros

- Ingresos USD: 1938509.75
- Costos USD: 722370.25
- Margen bruto USD: 1216139.50
- Ingresos PYG: 8722079056
- Costos PYG: 3248634744
- Margen bruto PYG: 5473444312

Son equivalencias monetarias historicas.
No representan beneficios netos ni operaciones cambiarias.

## Ejecucion

Configurar las credenciales mediante variables de entorno.

Instalar las dependencias dbt:

    cd dbt
    dbt deps --profiles-dir .
    dbt build --profiles-dir .
    dbt docs generate --profiles-dir .

Para ejecutar el pipeline integral, configurar
prefect/.env a partir de prefect/.env.example
y ejecutar prefect/pipeline.py con el entorno Prefect.

Los scripts conservan las rutas e identificadores
del laboratorio implementado en Azure.
Deben adaptarse para otros entornos.

## Dashboard

Ocho visualizaciones y tres filtros:

- Fecha.
- Canal.
- Producto.

La cotizacion historica responde solamente al filtro Fecha.

## Limitaciones

Los ingresos se atribuyen al producto principal
de cada orden. No se realiza distribucion por item.

Las devoluciones y paginas visitadas se almacenan,
pero no intervienen en el modelo OBT actual.

## Linaje de datos

![DAG Proyecto Final](evidencias/Proyecto_Final_DAG.png)

## Evidencias

La carpeta auditoria contiene resultados reales
de las validaciones realizadas durante el proyecto.

## Seguridad

No se publican tokens, contrasenas ni archivos .env reales.
La Clase 5 y la Clase 7 se mantienen independientes.