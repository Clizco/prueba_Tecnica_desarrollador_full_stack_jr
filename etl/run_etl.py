from __future__ import annotations

import argparse
import logging
import sqlite3
from pathlib import Path

import httpx

from etl.extract import fetch_people, resolve_planet_name
from etl.load import init_db, replace_people
from etl.transform import normalize_people


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
LOGGER = logging.getLogger("etl")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run SWAPI ETL into SQLite")
    parser.add_argument("--db-path", default="data/swapi.db", help="SQLite output path")
    parser.add_argument(
        "--base-url",
        default="https://swapi.info/api",
        help="SWAPI base URL",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    db_path = Path(args.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    planet_cache: dict[str, str] = {}

    with httpx.Client() as client:
        raw_people = fetch_people(client, args.base_url)

        def resolver(homeworld_url: str) -> str | None:
            return resolve_planet_name(client, homeworld_url, planet_cache)

        people_rows = normalize_people(raw_people, resolver)

    with sqlite3.connect(db_path) as connection:
        init_db(connection)
        loaded = replace_people(connection, people_rows)

    LOGGER.info("ETL finished. loaded_records=%s db=%s", loaded, db_path)


if __name__ == "__main__":
    main()
