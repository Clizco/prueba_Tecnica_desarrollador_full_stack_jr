# Prueba Tecnica Full Stack - H&M Panama (Hola Moda)

Este repositorio contiene mi solucion end-to-end para la prueba tecnica.
Construye un flujo completo desde ingesta de datos hasta visualizacion web:
ETL/ELT + API REST + Dashboard.

## Stack usado
- ETL: Python + httpx
- Base de datos: SQLite
- API: FastAPI (documentacion OpenAPI en `/docs`)
- Frontend: HTML/CSS/JavaScript + Chart.js
- Ejecucion local opcional con Docker Compose

## Arquitectura de la solucion
1. El ETL extrae personajes desde SWAPI.
2. El ETL transforma tipos, limpia valores `unknown` y calcula metricas por personaje.
3. El ETL carga la tabla `people` en SQLite (`data/swapi.db`).
4. FastAPI expone endpoints de consulta y analitica.
5. El frontend consume la API y presenta KPIs, graficas y filtros.

## Flujo de datos
```mermaid
flowchart LR
    A[SWAPI] --> B[Extract]
    B --> C[Transform]
    C --> D[(SQLite)]
    D --> E[FastAPI]
    E --> F[Dashboard]
```

## Endpoints principales
- `GET /health`
- `GET /people?limit=20&offset=0&search=luke&gender=male&homeworld=Tatooine`
- `GET /people?min_height=160&max_height=190`
- `GET /people/{person_id}`
- `GET /stats/overview`
- `GET /stats/gender`
- `GET /stats/homeworld?limit=10`
- `GET /stats/top-by-films?limit=5`

## Documentacion adicional
- Documento tecnico: `docs/technical_document.md`
- Guion de presentacion: `docs/presentation_outline.md`

## Como ejecutarlo (sin Docker)
1. Crear entorno virtual e instalar dependencias:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Ejecutar ETL:
```bash
python -m etl.run_etl --db-path data/swapi.db
```

3. Levantar API:
```bash
uvicorn api.main:app --reload --port 8000
```

4. Levantar frontend:
```bash
python -m http.server 8080 --directory frontend
```

5. Abrir:
- Swagger: `http://127.0.0.1:8000/docs`
- Dashboard: `http://127.0.0.1:8080`

## Como ejecutarlo con Docker
```bash
docker compose up --build
```

## Testing
```bash
pytest
```

## Configuracion de seguridad basica (API)
Opcionalmente puedes configurar origenes y hosts permitidos:

```bash
export API_ALLOWED_ORIGINS="http://127.0.0.1:8080,http://localhost:8080"
export API_ALLOWED_HOSTS="127.0.0.1,localhost"
```

La API incluye:
- CORS restringido por lista de origenes permitidos.
- Validacion de host permitido (TrustedHostMiddleware).
- Headers de seguridad basicos (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Content-Security-Policy`).
- Logging de requests con metodo, ruta, estado y tiempo de respuesta.

## Decisiones tecnicas y justificacion
- Elegi SWAPI porque permite demostrar ETL real con una fuente publica y sin autenticacion.
- Elegi SQLite para facilitar revision local y reproducibilidad rapida por parte del evaluador.
- Use FastAPI por su velocidad de desarrollo, validacion tipada y OpenAPI automatica.
- Separe ETL en `extract/transform/load` para mantener bajo acoplamiento y facilitar pruebas.

## Desafios encontrados y como los resolvi
- Variacion de respuesta de la fuente: se implemento soporte para formato paginado y formato lista.
- Calidad de datos (`unknown`, `n/a`): se normalizaron valores numericos a `NULL` cuando corresponde.
- Trazabilidad entre capas: mismas entidades y metricas desde ETL hasta frontend.

## Mejora funcional agregada
Ademas de los requerimientos base, agregue:
- Filtro por rango de altura en `/people` (`min_height`, `max_height`).
- Endpoint de analitica `/stats/top-by-films` para mostrar personajes con mas apariciones.

## Mejoras futuras
- Migrar a PostgreSQL para escenarios multiusuario.
- Agregar autenticacion, rate limiting y observabilidad.
- Programar ETL incremental con orquestador (Airflow/Prefect).
