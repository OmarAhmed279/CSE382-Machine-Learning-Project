# CSE382 City Hotel Machine Learning Project

City Hotel uses the bundled `data/H2.csv` for ADR regression, booking cancellation classification and customer segmentation. See [Task B results and leakage audit](docs/CLASSIFICATION.md) and the [historical Milestone 1 report](docs/MILESTONE1_REPORT.md).

GitHub repository: https://github.com/OmarAhmed279/CSE382-Machine-Learning-Project

**Submitted commit:** `cae8f64f0041d36764f32534d4a14757d252e607`

> [Project review](docs/PROJECT_REVIEW.md) and [testing report](docs/TESTING.md) are historical notes from earlier verification runs; use the latest files under `outputs/` and [docs/CLASSIFICATION.md](docs/CLASSIFICATION.md) for current results.

## Team members
- Omar Ahmed Hussien Ahmed Hussien: 24P0081
- Abderrahman Khaled Ahmed Mohamed Sobhy: 24P0475
- Youssef Mohamed Wafaey Abouelseoud Hafez: 24P0177
- Saifeldin Ahmed Mohammed Mohammed Salem: 24P0153
- Omar Abobakr Ebrahim Mohamed Mahmoud: 22P0054

## Current results at a glance

| Area | Current result | Where it is stored |
|---|---|---|
| Dataset | H2 City Hotel: 79,330 rows × 31 columns; 25,902 raw duplicate rows; 53,043 bookings after cleaning/invalid removal; regression uses 52,320 rows after the ADR domain rule | `data/H2.csv`, `outputs/eda_summary.json`, `outputs/eda_*.csv`, `outputs/eda_overview.png` |
| Regression (validation) | Best validation model: `random_forest` baseline — MAE 10.2629, RMSE 16.5658, R² 0.8226. All three families have baseline and tuned validation results | `outputs/regression/<model>/baseline_training_metrics.json`, `tuned_tune_metrics.json` |
| Regression (locked test) | Baseline test metrics exist for all three models (`random_forest` baseline: MAE 10.3170, RMSE 17.3513, R² 0.8095). Tuned locked-test metrics and a saved regression selection file are still incomplete | `outputs/regression/<model>/baseline_evaluate_metrics.json` |
| Classification | Selected: tuned `xgboost` by validation F1. Validation F1 0.5477, ROC-AUC 0.8113; locked-test F1 0.5464, recall 0.4908, ROC-AUC 0.8034 | `outputs/classification/model_comparison.csv`, `final_test_comparison.csv`, `selected_model.json` |
| PCA / LDA | 204 encoded columns → 30 PCA components (95.0007% variance); binary LDA uses 1 component. Original features perform best in the reported classification comparison; a regression original-vs-PCA comparison is also stored | `outputs/classification/dimensionality_comparison.csv`, `outputs/regression/dimensionality_comparison.csv` |
| Clustering | Three algorithms, baseline vs tuned; all tuned winners use k=2. Tuned K-Means silhouette 0.2957 (Davies–Bouldin 1.4889), Agglomerative 0.2954 (1.4847, 5k sample), GMM 0.1385 (2.7880, 20k sample) | `outputs/clustering/comparison.json`, per-algorithm metrics/profiles/plots |
| Verification | `python -m unittest discover -s tests -v` passes 4/4 when local artifacts are present; `compileall` and `node --check gui/app.js` pass; CLI prediction smoke tests pass | `tests/`, `outputs/` |

## Prediction and analysis points

- Regression predicts `ADR` from information available when the booking is created.
- Classification predicts `IsCanceled` when the booking is created using the 19-field booking-time contract.
- Clustering groups bookings using booking-time attributes only. `IsCanceled` is used only after fitting to help interpret clusters.
- Test partitions are isolated before final scoring and must not be used for tuning or model selection. Regression uses a fixed 64/16/20 split (seed 42). Classification uses a grouped split introduced in Milestone 2, replacing an earlier row split that had feature-vector overlap; see [docs/CLASSIFICATION.md](docs/CLASSIFICATION.md).
- `python main.py evaluate` scores frozen/saved models on the locked test partition. It does not retrain or select models.
- Saved clustering artifacts support out-of-sample assignment through `predict_cluster`: K-Means and GMM use native `predict`, while Agglomerative uses nearest-centroid assignment in the transformed feature space.

## Artifact and submission policy

Trained pipelines, fitted preprocessing objects and dimensionality-reduction objects are **local-only**. The `artifacts/` directory and `*.joblib.gz` files are ignored by git. **Do not commit them and do not include them in the submission ZIP.** The PDF requires the submission ZIP to contain source code, README, dependencies, report, result tables/figures and exact reproduction commands, while the trained artifacts remain available locally for the live discussion.

Before running tests, predictions or the live demo on a fresh checkout, generate the local artifacts using the commands below and verify they exist under `artifacts/regression/`, `artifacts/classification/` and `artifacts/clustering/`. `tests/test_classification.py::test_artifacts` requires the local classification artifacts, so run training/tuning before `unittest` on a fresh checkout. Keep `data/processed/`, `.venv/`, `__pycache__/` and fitted `.joblib.gz` files out of the submission ZIP as well.

## Classification run history

Train and tune save timestamped pipelines and metrics alongside the current version. Use `--run-id YYYYMMDD_HHMMSS` with `predict` or `evaluate` to load a matching local run. Earlier runs under `outputs/classification/runs/` predate the grouped protocol; the current results use run `20261218_162738`. Use fresh artifacts for the 19-field input schema. The original `compare-pca-lda` command remains available for a single model; use `reduce` for the complete comparison before `compare` and `finalize`.

## Local setup

Use CPython 3.11 on Windows, the tested environment. Extract the entire archive before running commands from the folder containing `main.py`. Use only trusted joblib files.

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

The project also includes `pyproject.toml` and `uv.lock` for `uv sync --locked`. The CLI uses paths relative to the project for data and outputs. The input CSV path is relative to your working directory.

## Start the GUI and use it

The dashboard is a local web interface served only on `127.0.0.1`. It reads the saved tables and plots under `outputs/` and loads trained pipelines from `artifacts/`; it never trains models while serving requests.

1. Set up the environment with the commands in [Local setup](#local-setup). Make sure the saved artifacts you want to use exist locally. From a fresh checkout, run the training commands in [Rebuild Task A](#rebuild-task-a-regression), [Rebuild Task B](#rebuild-task-b-classification) and [Clustering (Task C)](#clustering-task-c) first. If artifacts are already present on the discussion machine, skip training. Missing variants are marked `(not trained)` in the GUI and the server rejects them with a helpful message.

2. Start the live dashboard from the repository root:

```powershell
python main.py gui --serve
```

The terminal prints a URL such as `http://127.0.0.1:53000` and opens it in your default browser. Keep the terminal open while using the dashboard; press `Ctrl+C` to stop the server. The server uses a loopback-only port and serves only the dashboard files and images under `outputs/`.

3. Use the navigation pages:

- **Overview / Dataset**: project summary, dataset audit, missing values, cardinality, numeric summary and EDA plot.
- **Regression**: baseline vs tuned ADR results, tuning details, locked-test results, and a live ADR form that loads a saved regression pipeline.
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
python main.py predict --task regression --model random_forest --variant baseline --input sample_booking.csv
```

The first command loads the validation winner from `outputs/classification/selected_model.json`. The regression commands use the requested saved regression pipeline. No fitting occurs during prediction. `sample_booking.csv` includes extra columns for regression; classification ignores them and requires the 19 headers listed in its training JSON. If a saved artifact is missing, run the corresponding training/tuning command first or choose a model/variant marked ready in the dashboard.

**Known inference limitation:** the command-line `predict_regression` helper currently falls back to the baseline artifact when a requested tuned regression artifact is missing. Until that fallback is removed, do not claim a tuned regression prediction unless the local tuned `.joblib.gz` actually exists. The GUI/test-case endpoint checks artifact existence and returns an error instead. Removing this silent fallback is item 2 of the full-marks plan below.

## Rebuild Task A (regression)

```powershell
python main.py prepare --task regression
python main.py train --task regression --model all
python main.py tune --task regression --model all --cv 5 --n-iter 30
python main.py evaluate --task regression --model all --variant baseline
python main.py evaluate --task regression --model all --variant tuned
```

Notes:

- `train` saves all three baseline pipelines and validation metrics. `tune` saves tuned validation metrics, best parameters and the tuned artifact for each family. All tuned artifacts are local-only and ignored by git.
- `evaluate --variant baseline` records locked-test metrics for all three baseline models (already present in `outputs/regression/`).
- `evaluate --variant tuned` requires all three tuned artifacts to exist locally. On the current machine `linear_regression/tuned.joblib.gz` exists, but `hist_gradient_boosting/tuned.joblib.gz` and `random_forest/tuned.joblib.gz` are missing, so retrain them locally with the `tune` command before tuning evaluation/demo. `linear_regression` tuned test metrics have not been generated yet.
- Regression model selection must use validation only (stated criterion: lowest validation RMSE, tie-break validation R²). Random Forest baseline is the current validation leader. A saved `outputs/regression/selected_model.json` and a combined baseline/tuned comparison table are still required; do not choose a model from test results.

## Rebuild Task B (classification)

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

Prepare exports the grouped split and audit. Each run recomputes the same groups to avoid stale caches. Compare records the validation choice. Finalize scores the frozen candidates, writes tables and figures under `outputs/classification` and refreshes `gui/results.js`. Keep the test set out of selection. For a post-selection check of a saved variant use the following commands.

```powershell
python main.py evaluate --task classification --model all --variant baseline
python main.py evaluate --task classification --model all --variant tuned
python main.py predict --task classification --model decision_tree --variant pca --input sample_booking.csv
```

Model names are `logistic_regression`, `decision_tree` and `xgboost`. Explicit prediction variants include `baseline`, `tuned`, `original`, `pca` and `lda`. With an explicit model, prediction defaults to `tuned`. After training only a baseline, specify both its name and `--variant baseline`.

## Clustering (Task C)

```powershell
python main.py cluster --algorithm all
```

This runs K-Means, Agglomerative and GMM baselines and hyperparameter searches, saves local clustering artifacts under `artifacts/clustering/`, and writes metrics, search results, profiles, PCA visualisations, selection plots and the Agglomerative dendrogram under `outputs/clustering/`. `IsCanceled` is joined only after fitting for profile interpretation.

## Full pipeline

The existing `python main.py all` runs EDA, regression baselines, classification baselines, clustering and opens the dashboard snapshot. Prefer the separate Task A/Task B/Task C sequences above when reproducing final reported tables, because they preserve the tuned/reduction/reporting outputs and run folders. The dashboard snapshot is refreshed automatically after reporting finalize and whenever `python main.py gui` or `gui --serve` starts.

## Path to full marks (remaining work)

The project is functionally complete across all three tasks, but the following gaps should be closed before the final submission/discussion to target full marks:

| Priority | Remaining work | What to do | Requirements addressed |
|---|---|---|---|
| **P0** | Finish regression tuned evaluation and selection | Locally retrain/save the two missing tuned artifacts (`hist_gradient_boosting`, `random_forest`) with `tune --model ... --cv 5 --n-iter 30`; run `evaluate --task regression --model all --variant tuned`; add `outputs/regression/selected_model.json` using validation-only criterion; add a combined baseline/tuned validation+test CSV and show both tables in the report. Keep all artifacts local and out of git/ZIP. | Regression 6%, model comparison/selection, report |
| **P0** | Fix silent tuned→baseline regression fallback | In `src/regression/regression.py::predict_regression`, remove the fallback that loads the baseline artifact when a tuned artifact is missing; raise a clear `FileNotFoundError` naming the missing variant and retrain command. Add a test for every variant and for missing-artifact failure. | End-to-end application 3%, correctness/honesty |
| **P0** | Sync report and submission metadata | Regenerate the final report from the latest outputs (current repository report copy predates the baseline test metrics); add baseline test results and tuned status; mark `docs/PROJECT_REVIEW.md` and `docs/TESTING.md` clearly historical or update them; keep `docs/CSE382_CityML_Final_Report.pdf` or the final DOCX/PDF as the single submitted report; include the final report in the ZIP; put the final submitted commit SHA here in README. | Report 20%, deliverables, code quality 2% |
| **P1** | Record regression/clustering search traces and training time | Save `search_results.csv` (all parameter draws/fold scores) for regression tuning; record `search_seconds`/`fit_seconds` in regression and clustering metrics; add full search-space and optimization-metric documentation for all three tasks to the report/appendix; export a reproducible regression comparison table/figure. | Hyperparameter optimization/model comparison 5%, reproducibility |
| **P1** | Make regression reducer artifacts consistent | Either save all `original`/`pca` regression reducer artifacts and expose the comparison through the CLI (`python main.py reduce --task regression` is not currently wired), or clearly label the regression PCA comparison as validation-only and remove references to missing artifacts. Classification PCA/LDA artifacts are already complete for the requirement. | PCA/LDA 4%, artifact consistency |
| **P1** | Strengthen automated checks | Add tests for regression artifact existence and all baseline/tuned evaluations, regression prediction variants/missing-artifact error, clustering `predict_cluster` for all three algorithms, and optionally a lightweight dashboard API smoke test. Keep the existing classification tests; document that local artifacts must be generated first. | Code quality 2%, app reliability |
| **P1** | Team contribution and live-demo readiness | Every member should make genuine, identifiable commits under their own GitHub account (currently two members have only one commit each, and most M2 work landed after the 11 Dec deadline). Each member should be able to run the CLI, demo the GUI Test cases page, explain the leakage decisions, and interpret results for any task. Do not fabricate history; commit real fixes, tests, notes or verification output. | Discussion 40% (individual grade), GitHub contribution requirement |
| **P2** | Optional threshold and operating-point analysis | Add a validation-only discussion of the cancellation decision threshold (false-alarm vs missed-cancellation costs) without tuning on test; keep 0.5 as the frozen reporting point unless a new development evaluation is done. | Report/discussion quality (not a hard PDF requirement) |

## Submission checklist

- [ ] README includes the GitHub URL and final submitted commit SHA.
- [ ] Requirements/dependencies pinned (`requirements.txt`, `pyproject.toml`, `uv.lock`).
- [ ] Final report included in the ZIP and synced with the latest outputs.
- [ ] ZIP contains source, config, README, dependencies, report and result tables/figures.
- [ ] ZIP excludes `artifacts/`, `data/processed/`, `.venv/`, caches and fitted `.joblib.gz` files.
- [ ] Local artifacts for all baseline/tuned regression, classification and clustering variants are generated and verified before the live discussion.
- [ ] All team members can demonstrate the CLI/GUI and explain any component.

The repository link and team credits above come from the original export.
