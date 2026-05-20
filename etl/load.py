from __future__ import annotations

import sqlite3
from typing import Iterable


CREATE_PEOPLE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    gender TEXT,
    birth_year TEXT,
    height_cm INTEGER,
    mass_kg REAL,
    homeworld TEXT,
    films_count INTEGER NOT NULL DEFAULT 0,
    starships_count INTEGER NOT NULL DEFAULT 0,
    vehicles_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_ETL_RUNS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS etl_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    loaded_records INTEGER NOT NULL,
    ran_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db(connection: sqlite3.Connection) -> None:
    connection.execute(CREATE_PEOPLE_TABLE_SQL)
    connection.execute(CREATE_ETL_RUNS_TABLE_SQL)
    connection.commit()


def replace_people(connection: sqlite3.Connection, rows: Iterable[dict]) -> int:
    rows = list(rows)

    with connection:
        connection.execute("DELETE FROM people")
        connection.executemany(
            """
            INSERT INTO people (
                name,
                gender,
                birth_year,
                height_cm,
                mass_kg,
                homeworld,
                films_count,
                starships_count,
                vehicles_count
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    row["name"],
                    row["gender"],
                    row["birth_year"],
                    row["height_cm"],
                    row["mass_kg"],
                    row["homeworld"],
                    row["films_count"],
                    row["starships_count"],
                    row["vehicles_count"],
                )
                for row in rows
            ],
        )
        connection.execute(
            "INSERT INTO etl_runs (loaded_records) VALUES (?)",
            (len(rows),),
        )

    return len(rows)
