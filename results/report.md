# TMDB movie revenue study

M. Adil Nadeem (bsef23m509), M. Sheheryar (bsef23m528), Ahmad Bilal (bsef23m540), Waleed Daud (bsef23m544)

## Question and sample

We predicted reported gross revenue at release using production and calendar information. We collected 1100 unique releases through 2026-12-06 using annual date filters and descending vote count. Counts by release year follow.

|      |   movies |
|-----:|---------:|
| 2016 |      100 |
| 2017 |      100 |
| 2018 |      100 |
| 2019 |      100 |
| 2020 |      100 |
| 2021 |      100 |
| 2022 |      100 |
| 2023 |      100 |
| 2024 |      100 |
| 2025 |      100 |
| 2026 |      100 |

## Data quality and methods

Unknown budget, runtime and revenue values were recoded from zero to missing. We excluded 197 films with unknown revenue from modeling. Reported budgets ranged from $7 to $658,800,000, with median $45,000,000. We masked 432 observed inputs in a separate working copy. Actual missingness percentages by language group among earlier releases follow.

|                 |   budget |   revenue |   runtime |   movies |
|:----------------|---------:|----------:|----------:|---------:|
| English         |     12.7 |      17.2 |         0 |      813 |
| Other languages |     32.8 |      21.3 |         0 |       61 |

We retained potential outliers because blockbuster revenues and budgets can be genuine. Budget skew changed from 2.48 to -0.68 with a log transform. We compared median and nearest-neighbor imputation and the budget transformation on the same development folds.

| KNN   | log_budget   |         MAE |
|:------|:-------------|------------:|
| True  | False        | 1.52345e+08 |
| False | False        | 1.53262e+08 |
| False | True         | 1.80398e+08 |
| True  | True         | 1.81461e+08 |

We compared forward selection and backward elimination and retained budget, runtime, release_year, release_month, company_count. On separate training rows, Ridge CV MAE was $163,353,990 with all inputs and $160,685,836 with the selected subset.

## Results

The oldest 722 eligible films formed the training set. The newest 181 formed the final holdout. Three-fold validation and Ridge tuning used training rows only.

|               |      fold 1 |      fold 2 |      fold 3 |    mean MAE |     fold SD |
|:--------------|------------:|------------:|------------:|------------:|------------:|
| Ridge         | 1.64393e+08 | 1.78086e+08 | 1.39578e+08 | 1.60686e+08 | 1.95198e+07 |
| Decision tree | 1.81006e+08 | 1.72456e+08 | 1.4417e+08  | 1.65877e+08 | 1.9279e+07  |
| Random forest | 1.70039e+08 | 1.64065e+08 | 1.45029e+08 | 1.59711e+08 | 1.30615e+07 |

|   alpha |      CV MAE |
|--------:|------------:|
|     0.1 | 1.60773e+08 |
|     1   | 1.60686e+08 |
|    10   | 1.60073e+08 |
|   100   | 1.61678e+08 |

| model         | split   |         MAE |         MSE |        RMSE |    R2 |
|:--------------|:--------|------------:|------------:|------------:|------:|
| Ridge         | train   | 1.49339e+08 | 5.84127e+16 | 2.41687e+08 | 0.455 |
| Ridge         | test    | 1.9214e+08  | 1.26708e+17 | 3.5596e+08  | 0.16  |
| Decision tree | train   | 1.34348e+08 | 4.9463e+16  | 2.22403e+08 | 0.539 |
| Decision tree | test    | 1.76666e+08 | 1.32328e+17 | 3.63769e+08 | 0.122 |
| Random forest | train   | 7.22242e+07 | 1.67046e+16 | 1.29246e+08 | 0.844 |
| Random forest | test    | 1.73242e+08 | 1.16143e+17 | 3.40798e+08 | 0.23  |

## Interpretation and limitations

Random forest achieved the lowest test MAE of $173,241,808, against $202,612,706 for the training median. Its training MAE was $72,224,230 and test R² was 0.230. Mean actual minus predicted revenue was $19,466,605. The largest permutation effect was for budget ($100,443,386 change in MAE).

![Revenue residuals](residuals.png)

Films with many votes are overrepresented. Missing revenues limit which films can be evaluated. Recent films may still be earning revenue. Dollars are nominal, and TMDB metadata is a snapshot that can be revised after release. Estimates apply to films resembling this sample.

Data source: The Movie Database (TMDB). This product uses the TMDB API but is not endorsed or certified by TMDB.
