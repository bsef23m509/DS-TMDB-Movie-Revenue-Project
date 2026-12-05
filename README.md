# TMDB movie revenue project

M. Adil Nadeem (bsef23m509), M. Sheheryar (bsef23m528), Ahmad Bilal (bsef23m540), and Waleed Daud (bsef23m544).

From PowerShell in this directory, enter the TMDB API Read Access Token as `TMDB_ACCESS_TOKEN` or the API key as `TMDB_API_KEY` in `.env`. Either credential works. Keep this file local.

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe run_project.py
```

The default collects up to 100 released movies per year from 2016 through 2026, capped at the collection date. Cached responses in `data/raw` allow interrupted downloads to resume. For a smaller first run, use `run_project.py --per-year 15`. Rerunning with the default expands the sample and replaces the derived outputs. To reproduce the same collection cutoff, pass `--as-of YYYY-MM-DD` and retain the raw cache.

Read `movie_revenue.ipynb` from top to bottom. The completed run saves movie IDs and filters in `data/collection.json`, original flattened records in `data/movies.csv`, and the separate missing-data exercise in `data/movies_with_missing.csv`. The notebook and `modeling.py` reproduce preprocessing. The final report, model scores, predictions, and residual plot are in `results/`.

Advanced techniques used in this project are missingness pattern analysis and KNN imputation. Check that both are new to the team as required by the brief. The experiments measure whether KNN improves validation error.

This product uses the TMDB API but is not endorsed or certified by TMDB.
