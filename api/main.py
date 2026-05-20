from __future__ import annotations

import logging
import os
import sqlite3
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from api.db import get_connection
from api.schemas import GroupedMetric, OverviewStats, Person, TopCharacterByFilms

LOGGER = logging.getLogger("api")


def _env_list(name: str, default: str) -> list[str]:
    raw_value = os.getenv(name, default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


ALLOWED_ORIGINS = _env_list(
    "API_ALLOWED_ORIGINS",
    "http://127.0.0.1:8080,http://localhost:8080",
)
ALLOWED_HOSTS = _env_list(
    "API_ALLOWED_HOSTS",
    "127.0.0.1,localhost,testserver",
)

app = FastAPI(
    title="API de Personajes Star Wars",
    description="API REST sobre datos de SWAPI cargados por un proceso ETL en SQLite.",
    version="1.1.0",
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=ALLOWED_HOSTS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers_and_log(request: Request, call_next: Any) -> Any:
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'"

    LOGGER.info(
        "request method=%s path=%s status=%s duration_ms=%.2f client=%s",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
        request.client.host if request.client else "unknown",
    )
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/people", response_model=list[Person])
def list_people(
    limit: int = Query(default=20, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    gender: str | None = None,
    homeworld: str | None = None,
    search: str | None = None,
    min_height: int | None = Query(default=None, ge=1),
    max_height: int | None = Query(default=None, ge=1),
    order_by: str = Query(default="name"),
) -> list[dict[str, Any]]:
    allowed_order = {"name", "height_cm", "mass_kg", "films_count"}
    if order_by not in allowed_order:
        raise HTTPException(status_code=400, detail=f"order_by debe ser uno de: {sorted(allowed_order)}")

    if min_height is not None and max_height is not None and min_height > max_height:
        raise HTTPException(status_code=400, detail="min_height no puede ser mayor que max_height")

    sql = """
    SELECT id, name, gender, birth_year, height_cm, mass_kg, homeworld, films_count, starships_count, vehicles_count
    FROM people
    WHERE 1=1
    """
    params: list[Any] = []

    if gender:
        sql += " AND LOWER(gender) = LOWER(?)"
        params.append(gender)
    if homeworld:
        sql += " AND LOWER(homeworld) = LOWER(?)"
        params.append(homeworld)
    if search:
        sql += " AND LOWER(name) LIKE LOWER(?)"
        params.append(f"%{search}%")
    if min_height is not None:
        sql += " AND height_cm >= ?"
        params.append(min_height)
    if max_height is not None:
        sql += " AND height_cm <= ?"
        params.append(max_height)

    sql += f" ORDER BY {order_by} ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with get_connection() as connection:
        rows = connection.execute(sql, params).fetchall()

    return [dict(row) for row in rows]


@app.get("/people/{person_id}", response_model=Person)
def get_person(person_id: int) -> dict[str, Any]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, name, gender, birth_year, height_cm, mass_kg, homeworld, films_count, starships_count, vehicles_count
            FROM people
            WHERE id = ?
            """,
            (person_id,),
        ).fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")

    return dict(row)


@app.get("/stats/overview", response_model=OverviewStats)
def overview() -> dict[str, Any]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total_people,
                ROUND(AVG(height_cm), 2) AS avg_height_cm,
                ROUND(AVG(mass_kg), 2) AS avg_mass_kg,
                SUM(CASE WHEN height_cm IS NULL THEN 1 ELSE 0 END) AS unknown_height_count,
                SUM(CASE WHEN mass_kg IS NULL THEN 1 ELSE 0 END) AS unknown_mass_count
            FROM people
            """
        ).fetchone()

    return dict(row)


@app.get("/stats/gender", response_model=list[GroupedMetric])
def stats_by_gender() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT COALESCE(NULLIF(gender, ''), 'unknown') AS label, COUNT(*) AS total
            FROM people
            GROUP BY label
            ORDER BY total DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


@app.get("/stats/homeworld", response_model=list[GroupedMetric])
def stats_by_homeworld(limit: int = Query(default=10, ge=1, le=50)) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT COALESCE(NULLIF(homeworld, ''), 'unknown') AS label, COUNT(*) AS total
            FROM people
            GROUP BY label
            ORDER BY total DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


@app.get("/stats/top-by-films", response_model=list[TopCharacterByFilms])
def top_by_films(limit: int = Query(default=5, ge=1, le=20)) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, homeworld, films_count
            FROM people
            ORDER BY films_count DESC, name ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


@app.exception_handler(sqlite3.OperationalError)
async def sqlite_error_handler(_request: Request, exc: sqlite3.OperationalError) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": f"Error de base de datos: {exc}. Ejecuta ETL primero para crear y cargar datos."},
    )
