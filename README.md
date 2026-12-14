# TMDB movie revenue project

M. Adil Nadeem (bsef23m509), M. Sheheryar (bsef23m528), Ahmad Bilal (bsef23m540), and Waleed Daud (bsef23m544).

## Open the submission

Start with `TMDB_Movie_Revenue_Presentation.pptx` for the group presentation and its speaker notes. Read `results/report.md` for the report, or open `movie_revenue.ipynb` to inspect the saved plots, explanations and outputs. The submission uses the December 6, 2026 snapshot.

## Reproduce the analysis from the included data

Extract the entire ZIP before running the project. From PowerShell in the extracted project directory, create the environment, install the dependencies, and execute the notebook using the saved dataset.

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -c "from run_project import execute; execute()"
```

## Collect from TMDB

To run the collection step too, create a local `.env` file in the project directory and set either `TMDB_ACCESS_TOKEN` or `TMDB_API_KEY` to your own TMDB credential. Run the following command to use the submission cutoff and cached raw responses.

```powershell
.\venv\Scripts\python.exe run_project.py --as-of 2026-12-06
```

The default collects up to 100 released movies per year from 2016 through 2026, capped at the collection date. Cached responses in `data/raw` allow interrupted downloads to resume. For a smaller first run, use `run_project.py --per-year 15`. Rerunning with the default expands the sample and replaces the derived outputs. To reproduce the same collection cutoff, pass `--as-of YYYY-MM-DD` and retain the raw cache.

Read `movie_revenue.ipynb` from top to bottom. The completed run saves movie IDs and filters in `data/collection.json`, original flattened records in `data/movies.csv`, and the separate missing-data exercise in `data/movies_with_missing.csv`. The notebook and `modeling.py` reproduce preprocessing. The final report, model scores, predictions, and residual plot are in `results/`.

Advanced techniques used in this project are missingness pattern analysis and KNN imputation. Check that both are new to the team as required by the brief. The experiments measure whether KNN improves validation error.

This product uses the TMDB API but is not endorsed or certified by TMDB.
