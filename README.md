# CSE382 City Hotel Machine Learning Project

Milestone 1 implementation for the City Hotel (`H2.csv`) dataset. The project contains reproducible EDA plus one leakage-aware baseline for regression, classification, and clustering.

GitHub repository: https://github.com/OmarAhmed279/CSE382-Machine-Learning-Project

Submitted online commit SHA: **fill this after the integration PR is merged and before making the submission ZIP**.

## Team members

| Student ID | Name | GitHub |
|---|---|---|
| 24P0475 | Abderrahman Khaled Ahmed Mohamed Sobhy | `abderrahmankhaled` |
| 24P0177 | Youssef Mohamed Wafaey Abouelseoud Hafez | `Wafaeyy` |
| 24P0153 | SAIFELDIN AHMED MOHAMMED MOHAMMED SALEM | `0saiog` |
| 22P0054 | Omar Abobakr Ebrahim Mohamed Mahmoud | Account to be confirmed |

## Prediction and analysis points

- Regression predicts `ADR` from information available when the booking is created.
- Classification predicts `IsCanceled` when the booking is created.
- Clustering groups bookings using booking-time attributes only. `IsCanceled` is used only after fitting to help interpret clusters.
- Final supervised test partitions are created but are not evaluated in Milestone 1.

See [docs/MILESTONE1_REPORT.md](docs/MILESTONE1_REPORT.md) for feature decisions, leakage risks, preliminary results, contributions, and the Milestone 2 plan.

## Setup

Python 3.11 or newer is supported.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

The repository currently contains `data/H2.csv`. If it is absent, download the City Hotel file from:

https://raw.githubusercontent.com/afaq-ahmad/Hotel-booking-demand-Case-Study/master/H2.csv

## Milestone 1 commands

```powershell
python main.py analyze
python main.py train --task regression
python main.py train --task classification
python main.py cluster
python main.py gui
python main.py all
```

`python main.py all` runs every Milestone 1 task and opens the dashboard automatically when it finishes. Use `python main.py gui` when the outputs already exist and you only want to reopen the dashboard.

## Dashboard

The dashboard is written in plain HTML, CSS, and JavaScript. After generating the outputs, open it with:

```powershell
python main.py gui
```

It shows the dataset audit, validation metrics, EDA figures, clustering results, leakage decisions, and locked-test status without rerunning the models.

Results and figures are written to `outputs/`. Each command uses random seed 42 and paths relative to the repository, so it is not tied to one team member's computer.

## Current repository structure

```text
data/H2.csv
docs/MILESTONE1_REPORT.md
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

Saved fitted artifacts and end-user inference are Milestone 2 work. Generated model artifacts must be available locally for the final discussion but excluded from the submitted ZIP.
