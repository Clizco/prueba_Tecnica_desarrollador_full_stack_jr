# Documento Tecnico - Prueba Full Stack

## 1. Arquitectura de la solucion
La solucion se compone de 3 capas:
- ETL en Python: extrae y transforma datos de SWAPI.
- API en FastAPI: expone datos y metricas desde SQLite.
- Frontend web: consume la API y visualiza resultados.

### Componentes
- Fuente externa: SWAPI (`https://swapi.info/api`)
- ETL: `etl/extract.py`, `etl/transform.py`, `etl/load.py`, `etl/run_etl.py`
- Base de datos: `data/swapi.db`
- API: `api/main.py`
- Frontend: `frontend/index.html`, `frontend/app.js`, `frontend/styles.css`

## 2. Diagrama de flujo de datos
```mermaid
flowchart LR
    A[SWAPI] --> B[Extract]
    B --> C[Transform]
    C --> D[(SQLite)]
    D --> E[FastAPI]
    E --> F[Dashboard]
```

## 3. Explicacion del proceso ETL/ELT
1. Extraccion:
   - Se consulta la API de SWAPI para personajes.
   - Se soporta respuesta paginada o en formato lista.

2. Transformacion:
   - Se normalizan campos numericos (`height`, `mass`).
   - Se convierten valores no validos (`unknown`, `n/a`) a `NULL`.
   - Se calcula cantidad de peliculas, naves y vehiculos por personaje.
   - Se resuelve el nombre del planeta a partir de `homeworld`.

3. Carga:
   - Se inicializa estructura SQLite si no existe.
   - Se reemplaza el contenido de `people` en cada corrida.
   - Se registra una ejecucion ETL en tabla `etl_runs`.

## 4. Decisiones tecnicas importantes
- SWAPI se eligio por ser publica y no requerir autenticacion.
- SQLite se eligio por simplicidad para ejecucion local y evaluacion rapida.
- FastAPI se eligio por productividad y documentacion OpenAPI automatica.
- ETL dividido por responsabilidades para mejorar mantenibilidad y pruebas.

## 5. Seguridad basica implementada
- CORS restringido por `API_ALLOWED_ORIGINS`.
- Hosts permitidos por `API_ALLOWED_HOSTS`.
- Headers de seguridad basicos en responses.
- Consultas SQL parametrizadas para evitar inyeccion.

## 6. Logging y manejo de errores
- Logging de ETL por etapas y por solicitudes HTTP externas.
- Logging de requests en API (metodo, ruta, status, tiempo).
- Errores de validacion HTTP (400/404) y manejo de errores SQLite (500).

## 7. Pruebas
- Tests unitarios de transformaciones.
- Tests de endpoints API, incluyendo filtros y endpoint analitico adicional.
- Estado actual: pruebas en verde.

## 8. Escalabilidad y mejoras futuras
- Migrar SQLite a PostgreSQL.
- ETL incremental orquestado (Airflow/Prefect).
- Agregar autenticacion, rate limiting y observabilidad completa.
