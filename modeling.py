"""Small modeling helpers shared by the notebook's experiments."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["budget", "runtime", "release_year", "release_month", "genre_count", "company_count"]
CATEGORICAL = ["primary_genre", "original_language"]
FEATURES = NUMERIC + CATEGORICAL


def pipeline(columns, model, use_knn=False, log_budget=False):
    numeric = [c for c in columns if c in NUMERIC]
    categorical = [c for c in columns if c in CATEGORICAL]

    # Scaling first puts KNN distances on comparable units. StandardScaler ignores NaN.
    imputer = (
        KNNImputer(n_neighbors=5, keep_empty_features=True)
        if use_knn
        else SimpleImputer(strategy="median", keep_empty_features=True)
    )

    steps = []
    if log_budget and "budget" in numeric:
        from sklearn.preprocessing import FunctionTransformer

        numeric.remove("budget")
        steps.append((
            "log_budget",
            make_pipeline(
                FunctionTransformer(np.log1p),
                StandardScaler(),
                SimpleImputer(strategy="median", keep_empty_features=True),
            ),
            ["budget"],
        ))

    if numeric:
        steps.append(("numbers", make_pipeline(StandardScaler(), imputer), numeric))

    if categorical:
        steps.append((
            "categories",
            make_pipeline(
                SimpleImputer(strategy="constant", fill_value="Unknown"),
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
            categorical,
        ))

    return make_pipeline(ColumnTransformer(steps), model)


def cv_mae(estimator, X, y, folds):
    return -cross_val_score(estimator, X, y, scoring="neg_mean_absolute_error", cv=folds)


def select_features(X, y, direction, folds, use_knn, log_budget):
    """Add or remove one original column at a time. Stop when CV MAE stops improving."""
    selected = [] if direction == "forward" else FEATURES.copy()

    def score(columns):
        return cv_mae(pipeline(columns, Ridge(), use_knn, log_budget), X, y, folds).mean()

    best = score(selected) if selected else float("inf")
    history = []
    if selected:
        history.append((selected.copy(), best))

    while True:
        if direction == "forward":
            choices = [selected + [c] for c in FEATURES if c not in selected]
        else:
            choices = [[c for c in selected if c != drop] for drop in selected if len(selected) > 1]

        if not choices:
            break

        scores = [score(cols) for cols in choices]
        index = int(np.argmin(scores))
        if scores[index] >= best:
            break

        selected, best = choices[index], scores[index]
        history.append((selected.copy(), best))

    return selected, best, pd.DataFrame(history, columns=["features", "CV MAE"])


def metrics(y, predicted):
    mse = mean_squared_error(y, predicted)
    return dict(
        MAE=mean_absolute_error(y, predicted),
        MSE=mse,
        RMSE=np.sqrt(mse),
        R2=r2_score(y, predicted),
    )
