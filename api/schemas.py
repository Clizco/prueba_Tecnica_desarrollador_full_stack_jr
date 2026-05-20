from __future__ import annotations

from pydantic import BaseModel


class Person(BaseModel):
    id: int
    name: str
    gender: str | None
    birth_year: str | None
    height_cm: int | None
    mass_kg: float | None
    homeworld: str | None
    films_count: int
    starships_count: int
    vehicles_count: int


class OverviewStats(BaseModel):
    total_people: int
    avg_height_cm: float | None
    avg_mass_kg: float | None
    unknown_height_count: int
    unknown_mass_count: int


class GroupedMetric(BaseModel):
    label: str
    total: int


class TopCharacterByFilms(BaseModel):
    id: int
    name: str
    homeworld: str | None
    films_count: int
