from __future__ import annotations

import logging
from typing import Any

import httpx

LOGGER = logging.getLogger(__name__)


def fetch_json(client: httpx.Client, url: str) -> Any:
    response = client.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_people(client: httpx.Client, base_url: str) -> list[dict[str, Any]]:
    """Fetch all people from SWAPI, supporting paginated and list responses."""
    records: list[dict[str, Any]] = []
    next_url: str | None = f"{base_url.rstrip('/')}/people"

    while next_url:
        payload = fetch_json(client, next_url)

        if isinstance(payload, list):
            records.extend(payload)
            LOGGER.info("Fetched %s people from list endpoint", len(payload))
            break

        batch = payload.get("results", [])
        records.extend(batch)
        next_url = payload.get("next")
        LOGGER.info("Fetched page with %s people, next=%s", len(batch), bool(next_url))

    return records


def resolve_planet_name(client: httpx.Client, planet_url: str, cache: dict[str, str]) -> str | None:
    if not planet_url:
        return None
    if planet_url in cache:
        return cache[planet_url]

    try:
        payload = fetch_json(client, planet_url)
        name = payload.get("name")
    except Exception:  # noqa: BLE001
        LOGGER.exception("Could not fetch planet url: %s", planet_url)
        name = None

    cache[planet_url] = name
    return name
