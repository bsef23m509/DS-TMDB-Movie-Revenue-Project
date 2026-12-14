# TMDB movie revenue project

M. Adil Nadeem (bsef23m509), [M. Sheheryar](https://github.com/SheheryarB) (bsef23m528), [Ahmad Bilal](https://github.com/ahbilal220) (bsef23m540), and [Waleed Daud](https://github.com/waleeddaud) (bsef23m544).

How well can we predict a movie’s reported revenue using information available at release? For our Data Science semester project, we collected 1,100 movies from The Movie Database (TMDB) and compared three regression models. We assumed the production team knew the budget at release and excluded audience votes and popularity from the model inputs.

[Executed notebook](movie_revenue.ipynb) · [Project report](results/report.md) · [Group presentation](TMDB_Movie_Revenue_Presentation.pptx) · [Submission ZIP](TMDB_Semester_Project_Submission.zip)

## Data and findings

We collected 100 releases per year from 2016 through December 6, 2026, ranking each year’s films by vote count. Of the 1,100 films, 903 had reported revenue. We trained on the earliest 722 and tested on the latest 181 to see how the models performed on later releases.

| Model | Mean absolute error on the test set | Test R² |
|---|---:|---:|
| Random forest | $173.2 million | 0.230 |
| Decision tree | $176.7 million | 0.122 |
| Ridge regression | $192.1 million | 0.160 |

The random forest reduced average error by 14.5% compared with always predicting the training-set median ($202.6 million average error). Budget was its most influential input, but predictions for individual films still varied widely from reported revenue. Selecting movies by vote count also favors widely viewed releases. [Model comparison](results/model_comparison.csv) · [Per-film predictions](results/predictions.csv)

## Reproduce the saved analysis

The notebook includes its charts and outputs for reading directly on GitHub. To rerun it locally with the same data:

1. Clone or download this repository. Extract the `data` folder from `TMDB_Semester_Project_Submission.zip` and place it beside `movie_revenue.ipynb`. The resulting path should be `data/movies.csv`. The archive contains the original API responses, collection log, and working dataset.
2. From the repository root, run the following commands in PowerShell with Python 3.12 installed. This uses the saved snapshot and requires no TMDB credentials.

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -c "from run_project import execute; execute()"
```

The notebook covers missingness patterns, KNN imputation, exploratory analysis, feature selection, model tuning, and evaluation. Rerunning it updates the notebook outputs and the files in `results/`.

## Collect movies from TMDB

To run the collector, create a local `.env` file in the repository root. Set either `TMDB_ACCESS_TOKEN` to your TMDB API Read Access Token or `TMDB_API_KEY` to your API key. After installing the dependencies above, run the full project with the original release-date cutoff:

```powershell
.\venv\Scripts\python.exe run_project.py --as-of 2026-12-06
```

The collector reuses responses in `data/raw/` and fetches missing responses from TMDB. A fresh download may differ from the archived snapshot because TMDB records can change. [Collection code](collect.py)

This product uses the TMDB API but is not endorsed or certified by TMDB.
