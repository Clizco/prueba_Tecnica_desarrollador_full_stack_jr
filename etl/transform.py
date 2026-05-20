from __future__ import annotations

from typing import Any, Callable


def _to_int(value: str | None) -> int | None:
    if not value or value in {"unknown", "n/a", "none"}:
        return None
    try:
        return int(value.replace(",", ""))
    except ValueError:
        return None


def _to_float(value: str | None) -> float | None:
    if not value or value in {"unknown", "n/a", "none"}:
        return None
    try:
        return float(value.replace(",", ""))
    except ValueError:
        return None


def normalize_people(
    people: list[dict[str, Any]],
    homeworld_resolver: Callable[[str], str | None],
) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []

    for person in people:
        homeworld_url = person.get("homeworld")
        homeworld_name = homeworld_resolver(homeworld_url) if homeworld_url else None

        normalized.append(
            {
                "name": person.get("name"),
                "gender": person.get("gender"),
                "birth_year": person.get("birth_year"),
                "height_cm": _to_int(person.get("height")),
                "mass_kg": _to_float(person.get("mass")),
                "homeworld": homeworld_name,
                "films_count": len(person.get("films", [])),
                "starships_count": len(person.get("starships", [])),
                "vehicles_count": len(person.get("vehicles", [])),
            }
        )

    return normalized
