# CSE382 City Hotel Machine Learning Project

Machine learning project for the City Hotel (`H2.csv`) dataset. The repository contains reproducible EDA, leakage-aware supervised regression and classification pipelines with baseline/optimized runs, and three tuned clustering algorithms.

GitHub repository: https://github.com/OmarAhmed279/CSE382-Machine-Learning-Project

See [docs/PROJECT_REVIEW.md](docs/PROJECT_REVIEW.md) for the full project review and remaining Milestone 2 gaps.

## Team members
- Omar Ahmed Hussien Ahmed Hussien: 24P0081
- Abderrahman Khaled Ahmed Mohamed Sobhy: 24P0475  
- Youssef Mohamed Wafaey Abouelseoud Hafez: 24P0177  
- Saifeldin Ahmed Mohammed Mohammed Salem: 24P0153  
- Omar Abobakr Ebrahim Mohamed Mahmoud: 22P0054

## Prediction and analysis points

- Regression predicts `ADR` from information available when the booking is created.
- Classification predicts `IsCanceled` when the booking is created.
- Clustering groups bookings using booking-time attributes only. `IsCanceled` is used only after fitting to help interpret clusters.
- Final supervised test partitions were locked in Milestone 1; Milestone 2 adds evaluation on the locked test set through `python main.py evaluate`.
- Saved clustering artifacts support out-of-sample assignment through `predict_cluster`: K-Means and GMM use native `predict`, while Agglomerative uses nearest-centroid assignment in the transformed feature space.

See [docs/MILESTONE1_REPORT.md](docs/MILESTONE1_REPORT.md) for the historical Milestone 1 report and [docs/PROJECT_REVIEW.md](docs/PROJECT_REVIEW.md) for the current whole-project review, verification results, and remaining gaps.

## Setup

Python 3.11 or newer is supported.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

The repository currently contains `data/H2.csv`. If it is absent, download the City Hotel file from:

https://raw.githubusercontent.com/afaq-ahmad/Hotel-booking-demand-Case-Study/master/H2.csv

## Commands

```powershell
python main.py analyze
python main.py prepare --task regression
python main.py prepare --task classification
python main.py train --task regression --model all
python main.py tune --task regression --model all --cv 5 --n-iter 20
python main.py evaluate --task regression --model all --variant tuned
python main.py train --task classification --model all
python main.py tune --task classification --model all --cv 5 --n-iter 20
python main.py evaluate --task classification --model all --variant tuned
python main.py compare-pca-lda --model logistic_regression
python main.py cluster --algorithm all
python main.py predict --task regression --model linear_regression --variant tuned --input path/to/bookings.csv
python main.py predict --task classification --model xgboost --variant tuned --input path/to/bookings.csv
python main.py gui
python main.py all
```

Regression models: `linear_regression`, `hist_gradient_boosting`, `random_forest`.
Classification models: `logistic_regression`, `decision_tree`, `xgboost`.
Clustering algorithms: `kmeans`, `agglomerative`, `gmm`.

Classification runs are stored under `outputs/classification/runs/<run_id>/` and artifacts under `artifacts/classification/<model>/`. `evaluate --task classification` and `predict --task classification` default to the latest matching run; pass `--run-id <id>` to select a specific run. Clustering artifacts are stored under `artifacts/clustering/<algorithm>/<variant>.joblib.gz`; `predict_cluster` supports K-Means, GMM, and Agglomerative (nearest-centroid fallback).

`python main.py all` runs EDA, trains all supervised baselines, runs all clustering algorithms, and opens the dashboard automatically. Use `python main.py gui` when the outputs already exist and you only want to reopen the dashboard.

## Dashboard

The dashboard is written in plain HTML, CSS, and JavaScript. After generating the outputs, open it with:

```powershell
python main.py gui
```

It shows the dataset audit, validation metrics, EDA figures, clustering results, leakage decisions, and locked-test status without rerunning the models.

Results and figures are written to `outputs/`. Each command uses random seed 42 and paths relative to the repository, so it is not tied to one team member's computer.

## Current repository structure

```text
artifacts/            # generated locally (not committed)
data/H2.csv
docs/
  MILESTONE1_REPORT.md
  PROJECT_REVIEW.md
gui/                  # static HTML/CSS/JS dashboard
main.py
outputs/
src/
  classification/
  clustering/
  data/
  eda/
  features/
  preprocessing/
  regression/
```

Generated fitted artifacts are saved locally under `artifacts/` and are intentionally excluded from Git; saved splits are written under `data/processed/splits/`. For the final university submission ZIP, leave out `.git`, `.venv`, and generated caches, but keep source, data, report, and outputs; artifacts should be available locally for the final discussion.
