import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from api import db
from api.main import app
from etl.load import init_db, replace_people


def seed_db(path: Path) -> None:
    with sqlite3.connect(path) as connection:
        init_db(connection)
        replace_people(
            connection,
            [
                {
                    "name": "Luke Skywalker",
                    "gender": "male",
                    "birth_year": "19BBY",
                    "height_cm": 172,
                    "mass_kg": 77,
                    "homeworld": "Tatooine",
                    "films_count": 4,
                    "starships_count": 2,
                    "vehicles_count": 2,
                },
                {
                    "name": "Leia Organa",
                    "gender": "female",
                    "birth_year": "19BBY",
                    "height_cm": 150,
                    "mass_kg": 49,
                    "homeworld": "Alderaan",
                    "films_count": 4,
                    "starships_count": 0,
                    "vehicles_count": 1,
                },
                {
                    "name": "Darth Vader",
                    "gender": "male",
                    "birth_year": "41.9BBY",
                    "height_cm": 202,
                    "mass_kg": 136,
                    "homeworld": "Tatooine",
                    "films_count": 4,
                    "starships_count": 1,
                    "vehicles_count": 0,
                },
            ],
        )


def with_seeded_client(tmp_path: Path) -> tuple[TestClient, Path]:
    db_file = tmp_path / "test.db"
    seed_db(db_file)

    original = db.DB_PATH
    db.DB_PATH = db_file
    client = TestClient(app)
    return client, original


def restore_db_path(original: Path) -> None:
    db.DB_PATH = original


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_people_list_with_seeded_database(tmp_path: Path) -> None:
    client, original = with_seeded_client(tmp_path)

    try:
        response = client.get("/people?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
    finally:
        restore_db_path(original)


def test_people_filter_by_height_range(tmp_path: Path) -> None:
    client, original = with_seeded_client(tmp_path)

    try:
        response = client.get("/people?min_height=160&max_height=180")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "Luke Skywalker"
    finally:
        restore_db_path(original)


def test_people_invalid_height_range_returns_400(tmp_path: Path) -> None:
    client, original = with_seeded_client(tmp_path)

    try:
        response = client.get("/people?min_height=200&max_height=100")
        assert response.status_code == 400
        assert "min_height" in response.json()["detail"]
    finally:
        restore_db_path(original)


def test_overview_stats_with_seeded_database(tmp_path: Path) -> None:
    client, original = with_seeded_client(tmp_path)

    try:
        response = client.get("/stats/overview")
        assert response.status_code == 200
        body = response.json()
        assert body["total_people"] == 3
    finally:
        restore_db_path(original)


def test_top_by_films_endpoint(tmp_path: Path) -> None:
    client, original = with_seeded_client(tmp_path)

    try:
        response = client.get("/stats/top-by-films?limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all("films_count" in row for row in data)
    finally:
        restore_db_path(original)
