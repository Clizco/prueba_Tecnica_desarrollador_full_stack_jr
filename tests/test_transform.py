from etl.transform import normalize_people


def test_normalize_people_transforms_numeric_and_counts() -> None:
    input_people = [
        {
            "name": "Luke",
            "gender": "male",
            "birth_year": "19BBY",
            "height": "172",
            "mass": "77",
            "homeworld": "https://swapi.info/api/planets/1",
            "films": ["a", "b"],
            "starships": ["x"],
            "vehicles": ["v1", "v2"],
        },
        {
            "name": "Mystery",
            "gender": "n/a",
            "birth_year": "unknown",
            "height": "unknown",
            "mass": "unknown",
            "homeworld": None,
            "films": [],
            "starships": [],
            "vehicles": [],
        },
    ]

    rows = normalize_people(input_people, lambda _url: "Tatooine")

    assert rows[0]["height_cm"] == 172
    assert rows[0]["mass_kg"] == 77.0
    assert rows[0]["films_count"] == 2
    assert rows[0]["starships_count"] == 1
    assert rows[0]["vehicles_count"] == 2
    assert rows[0]["homeworld"] == "Tatooine"
    assert rows[1]["height_cm"] is None
    assert rows[1]["mass_kg"] is None
