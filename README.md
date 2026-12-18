# CSE382 City Hotel Machine Learning Project

City Hotel uses the bundled H2.csv for ADR regression, booking cancellation classification and customer segmentation. See [Task B results and leakage audit](docs/CLASSIFICATION.md) and the [original milestone](docs/MILESTONE1_REPORT.md).

GitHub repository: https://github.com/OmarAhmed279/CSE382-Machine-Learning-Project

See [project review](docs/PROJECT_REVIEW.md) for earlier verification and [Task B test results](docs/TESTING.md) for the classification export.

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

## Classification run history

Train and tune save timestamped pipelines and metrics alongside the current version. Use --run-id YYYYMMDD_HHMMSS with predict or evaluate to load a matching local run. Earlier results in outputs/classification/runs predate the grouped protocol. Use fresh artifacts for the 19-field input schema. The original compare-pca-lda command remains available for a single model. Use reduce for the complete comparison before compare and finalize.

## Local setup

Use CPython 3.11 on Windows, the tested environment. Extract the entire archive before running commands from the folder containing main.py. Use only trusted joblib files.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:LOKY_MAX_CPU_COUNT="4"
python main.py --help
```

The project also includes pyproject.toml and uv.lock for uv sync --locked. The CLI uses paths relative to the project for data and outputs. The input CSV path is relative to your working directory.

## Start the GUI and use it

The dashboard is a local web interface served only on `127.0.0.1`. It reads the saved tables and plots under `outputs/` and loads trained pipelines from `artifacts/`; it never trains models while serving requests.

1. Set up the environment with the commands in [Local setup](#local-setup). Make sure the saved artifacts you want to use exist locally. From a fresh checkout, run the training commands in [Rebuild Task B](#rebuild-task-b) and [Team workflows](#team-workflows) first. If artifacts are already present, skip training. Missing variants are marked `(not trained)` in the GUI and the server rejects them with a helpful message.

2. Start the live dashboard from the repository root:

```powershell
python main.py gui --serve
```

The terminal prints a URL such as `http://127.0.0.1:53000` and opens it in your default browser. Keep the terminal open while using the dashboard; press `Ctrl+C` to stop the server. The server uses a loopback-only port and serves only the dashboard files and images under `outputs/`.

3. Use the navigation pages:

- **Overview / Dataset**: project summary, dataset audit, missing values, cardinality, numeric summary and EDA plot.
- **Regression**: baseline vs tuned ADR results, tuning details, locked-test results, and a live ADR form that loads the selected saved regression pipeline.
- **Classification**: validation/test comparison, tuning details, PCA/LDA comparison, plots, a live cancellation form, and a CSV upload for classification-only batch predictions.
- **Test cases**: a combined live demo page. Enter booking-time fields (sample values are pre-filled), choose any trained regression and classification model/variant, and click **Run live prediction** to receive both the predicted ADR and cancellation decision/probability. Each run is added to **Saved test case results**. **Load sample booking** restores the sample values, and **Clear results** clears the live table. Under **Batch test cases**, upload a CSV with 1-100 bookings (up to 100 KB) to run both saved models on every row and view the live results table. CSV uploads on this page use the regression and classification models currently selected above.
- **Clustering**: baseline vs tuned clustering comparison, search candidates, cluster profile selector, PCA plots and dendrogram.
- **Leakage audit**: cleaning and grouped split audit.

4. For an offline results view without live prediction, run:

```powershell
python main.py gui
```

This refreshes `gui/results.js` from `outputs/` and opens `gui/index.html` in the browser. All saved result pages, tables and plots work offline; the live prediction forms and CSV uploads are disabled until you start the server with `python main.py gui --serve`.

### CLI prediction examples

The same saved artifacts can also be used without opening the browser:

```powershell
python main.py predict --task classification --input sample_booking.csv
python main.py predict --task regression --model linear_regression --variant tuned --input sample_booking.csv
```

The first command loads the validation winner from `outputs/classification/selected_model.json`. The second uses the saved regression pipeline. No fitting occurs during prediction. `sample_booking.csv` includes extra columns for regression; classification ignores them and requires the 19 headers listed in its training JSON. If a saved artifact is missing, run the corresponding training/tuning command first or choose a model/variant marked ready in the dashboard.

## Rebuild Task B

```powershell
python main.py analyze
python main.py prepare --task classification
python main.py train --task classification --model all
python main.py tune --task classification --model all --cv 5 --n-iter 20
python main.py reduce --task classification
python main.py compare --task classification
python main.py finalize --task classification
python -m unittest discover -s tests -v
```

Prepare exports the grouped split and audit. Each run recomputes the same groups to avoid stale caches. Compare records the validation choice. Finalize scores the frozen candidates, writes tables and figures under outputs/classification and refreshes gui/results.js. Keep the test set out of selection. For a post-selection check of a saved variant use the following commands.

```powershell
python main.py evaluate --task classification --model all --variant baseline
python main.py evaluate --task classification --model all --variant tuned
python main.py predict --task classification --model decision_tree --variant pca --input sample_booking.csv
```

Model names are logistic_regression, decision_tree and xgboost. Explicit prediction variants include baseline, tuned, original, pca and lda. With an explicit model, prediction defaults to tuned. After training only a baseline, specify both its name and --variant baseline.

## Team workflows

```powershell
python main.py prepare --task regression
python main.py train --task regression --model all
python main.py tune --task regression --model linear_regression --cv 5 --n-iter 20
python main.py cluster --algorithm all
```

Use --model all on the regression tuning command to run the full team search. Evaluate regression only after that task's selection. The existing `python main.py all` runs EDA, supervised baselines, clustering and opens the dashboard snapshot. Use the separate Task B sequence for tuning and reporting. The dashboard snapshot is also refreshed automatically after reporting finalize and whenever `python main.py gui` or `gui --serve` starts. Keep artifacts/, data/processed/, environment folders, caches and package metadata out of the submission. The repository link and team credits above come from the original export.
