"""Collect one row per released movie. Cached responses let interrupted runs resume."""

import argparse
import json
import os
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    temporary.replace(path)


def fetch(session, route, path, params=None):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    try:
        response = session.get(
            "https://api.themoviedb.org/3/" + route,
            params=params,
            timeout=30,
        )
    except requests.RequestException:
        raise SystemExit("TMDB connection failed. Check connectivity and retry to resume.") from None

    if response.status_code == 404 and route.startswith("movie/"):
        return {}
    if not response.ok:
        raise SystemExit(f"TMDB returned HTTP {response.status_code} for {route}. Check credentials and retry.")

    payload = response.json()
    save_json(path, payload)
    return payload


def flatten(movie):
    fields = ["id", "title", "release_date", "budget", "revenue", "runtime",
              "original_language", "vote_count", "vote_average", "popularity"]
    row = {field: movie.get(field) for field in fields}
    genres = [g["name"] for g in movie.get("genres", [])]

    row.update(
        genres="|".join(genres),
        primary_genre=genres[0] if genres else None,
        genre_count=len(genres),
        company_count=len(movie.get("production_companies", [])),
        in_collection=bool(movie.get("belongs_to_collection")),
    )
    return row


def collect(folder, per_year, as_of):
    load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")
    session = requests.Session()
    token = os.getenv("TMDB_ACCESS_TOKEN")
    key = os.getenv("TMDB_API_KEY")

    if token:
        session.headers["Authorization"] = f"Bearer {token}"
    elif key:
        session.params["api_key"] = key
    else:
        raise SystemExit("Fill TMDB_ACCESS_TOKEN or TMDB_API_KEY in .env, save, then rerun.")

    retry = Retry(
        total=4, backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))

    rows, seen, log = [], set(), []

    for year in range(2016, min(2026, as_of.year) + 1):
        start = date(year, 1, 1).isoformat()
        end = min(as_of, date(year, 12, 31)).isoformat()
        ids = []
        page = 1

        while len(ids) < per_year:
            params = {
                "primary_release_date.gte": start,
                "primary_release_date.lte": end,
                "sort_by": "vote_count.desc",
                "page": page,
            }
            raw = folder / "raw"
            result = fetch(session, "discover/movie", raw / f"discover_{end}_{page}.json", params)

            for item in result["results"]:
                movie_id = item["id"]
                if movie_id in seen:
                    continue

                detail = fetch(session, f"movie/{movie_id}", raw / f"movie_{movie_id}.json")
                if detail.get("status") != "Released" or not start <= (detail.get("release_date") or "") <= end:
                    continue

                rows.append(flatten(detail))
                ids.append(movie_id)
                seen.add(movie_id)
                if len(ids) == per_year:
                    break

            if len(ids) >= per_year or page >= min(result["total_pages"], 500):
                break
            page += 1

        log.append(dict(
            year=year, start=start, end=end, sort="vote_count.desc",
            pages_read=page, available_pages=result["total_pages"],
            available_results=result["total_results"], count=len(ids), ids=ids,
        ))
        print(f"{year}: {len(ids)} movies", flush=True)

    if not rows:
        raise SystemExit("No released movies collected.")

    pd.DataFrame(rows).to_csv(folder / "movies.csv", index=False)
    save_json(folder / "collection.json", {
        "as_of": str(as_of),
        "requested_per_year": per_year,
        "rationale": "Vote count favors widely viewed films and provides a reproducible ordering within cached pages. This biases the sample toward popular releases.",
        "years": log,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-year", type=int, default=100)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()

    if args.per_year < 1 or not date(2016, 1, 1) <= args.as_of <= date.today():
        parser.error("Use a positive sample size and a collection date from 2016 through today.")

    collect(Path("data"), args.per_year, args.as_of)
