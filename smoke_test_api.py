"""Quick smoke tests for the FastAPI endpoints.
Run server first: uvicorn api:app --reload
Optionally set LOL_API_URL to point to a different base URL.
"""

import os
import requests

BASE_URL = os.getenv("LOL_API_URL", "http://localhost:8000").rstrip("/")


def hit(path: str, payload: dict) -> None:
    url = f"{BASE_URL}{path}"
    try:
        resp = requests.post(url, json=payload, timeout=5)
        print(f"POST {url} -> {resp.status_code}")
        resp.raise_for_status()
        print(resp.json())
    except requests.exceptions.RequestException as exc:
        print(f"Request failed: {exc}")


if __name__ == "__main__":
    print(f"Using base URL: {BASE_URL}\n")

    hit(
        "/predict/early",
        {
            "firstBlood": 1,
            "firstTower": 1,
            "firstDragon": 0,
            "firstRiftHerald": 1,
        },
    )

    hit(
        "/predict/mid",
        {
            "tower_diff": 3,
            "dragon_diff": 1,
            "baron_diff": 1,
            "riftHerald_diff": 0,
        },
    )
