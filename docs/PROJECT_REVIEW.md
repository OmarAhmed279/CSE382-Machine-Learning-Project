# Project Review — CSE382 City Hotel ML

**Review date:** 2026-12-17  
**Reviewed main commit:** `1f9419c` (classification pipeline completed by zame)  
**Fixes merged:** PR #4 → `main` at `858a6f0`  
**Follow-up on `main`:** Agglomerative out-of-sample inference fallback and documentation cleanup  
**Purpose:** verify the current project end-to-end, document fixes made in PR #4, and list remaining risks/gaps before final submission.

---

## 1. Executive summary

The project has a solid structure: shared data loading/cleaning, leakage-aware splitting, EDA, three regression models, three classification models with PCA/LDA comparison, three tuned clustering algorithms, a CLI, and a static dashboard.

The latest classification work on `main` added a complete three-model pipeline and PCA/LDA comparison, but the repository still had blocking integration issues:

1. `main.py` imported `run_classification_baseline`, which no longer exists in the new classification module, so every CLI command failed at import.
2. Classification training saves run-specific artifacts (`baseline_<run_id>.joblib.gz`), while evaluate/predict defaulted to a non-existent canonical artifact path.
3. Regression baselines silently forced PCA (0.95), degrading the linear baseline from MAE ≈ 16.0 to ≈ 20.2.
4. `SGDRegressor` was not seeded, making repeated linear regression runs slightly non-deterministic.
5. `scipy` was imported directly but missing from `pyproject.toml`.

These were fixed in PR #4 (merged to `main` as `858a6f0`). A high-priority data issue remains for the team: the new classification split uses `clean_common(load_h2(), False)`, which keeps 25,902 exact duplicate rows. Details and recommendations are in Section 4.

---

## 2. Changes in PR #4 (merged)

| Area | Change |
|---|---|
| CLI | Fixed imports and dispatch to the current classification API (`train`, `tune`, `evaluate`, `predict`); added `compare-pca-lda` command; added optional `--run-id` for classification evaluate/predict |
| Classification artifacts | `get_artifact_path()` resolves the latest matching run artifact when `run_id` is omitted (canonical path first, then latest timestamped artifact) |
| Regression | Baseline pipeline defaults to no PCA again; tuning enables the PCA step only so `pca__n_components` remains searchable; `SGDRegressor` seeded with `RANDOM_STATE` |
| Dependencies | Added `scipy>=1.11` to `pyproject.toml`; refreshed `uv.lock` |
| Docs | Updated README commands/models/run layout; fixed stale classification output path in `MILESTONE1_REPORT.md`; added this review |

The classification pipeline implementation itself (three models, run folders, PCA/LDA comparison) was kept from `main`; PR #4 only fixed integration and workflow issues around it.

**Follow-up after merge:** `src/clustering/clustering.py` now stores centroid prototypes on Agglomerative artifacts and `predict_cluster()` assigns new bookings by nearest centroid in the transformed feature space. README, this review, and the clustering report were updated to match.

---

## 3. Verification performed

- `python -m compileall -q main.py src` — passes.
- `python main.py --help` — shows all commands including `compare-pca-lda`.
- `python main.py prepare --task classification` — regenerates the classification split used by the new pipeline.
- `python main.py train --task classification --model all` — passes for `logistic_regression`, `decision_tree`, `xgboost`.
- `python main.py evaluate --task classification --model logistic_regression --variant baseline` — passes using latest-run artifact resolution.
- `python main.py predict --task classification --model xgboost --variant baseline --input ...` — passes.
- `python main.py compare-pca-lda --model logistic_regression` — passes and reproduces `pca_lda_comparison.json`.
- `python main.py train --task regression --model linear_regression` — passes; repeated runs produce identical metrics files (deterministic).
- `python main.py cluster --algorithm agglomerative` — passes (tuned k=2, ward, Silhouette 0.2954); clustering metrics are unchanged.
- `predict_cluster` verified for all three algorithms: K-Means and GMM use native `predict`; Agglomerative baseline and tuned artifacts assign new bookings through the nearest-centroid fallback.
- All JSON outputs parse; `node --check gui/app.js` passes.

### Current baseline results

**Regression (validation split; 53,043 deduplicated bookings for regression):**

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| `linear_regression` (SGD) | 16.0790 | 22.0719 | 0.6850 |
| `hist_gradient_boosting` | 11.9953 | 17.6994 | 0.7974 |
| `random_forest` | 10.2646 | 16.5836 | 0.8222 |

**Classification (validation split; 78,899 rows because duplicates are currently kept):**

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| `logistic_regression` | 0.8043 | 0.8318 | 0.6683 | 0.7411 | 0.8837 | 0.8710 |
| `decision_tree` | 0.8401 | 0.8042 | 0.8176 | 0.8109 | 0.8389 | 0.7385 |
| `xgboost` | 0.8522 | 0.8586 | 0.7749 | 0.8146 | 0.9347 | 0.9237 |

**Clustering (tuned, minimum cluster share 5%, 53,043 deduplicated bookings):**

| Algorithm | Config | Silhouette ↑ | Davies–Bouldin ↓ |
|---|---|---:|---:|
| `kmeans` | k=2, full data | 0.2957 | 1.4889 |
| `agglomerative` | k=2, ward, 5k sample | 0.2954 | 1.4847 |
| `gmm` | k=2, tied, 20k sample | 0.1385 | 2.7880 |

**PCA/LDA comparison (validation, current main output):**

| Representation | Model | Accuracy | F1 | ROC-AUC |
|---|---|---:|---:|---:|
| Original | logistic regression | 0.8043 | 0.7411 | 0.8837 |
| PCA (30 comps, 95.1% variance) | logistic regression | 0.7914 | 0.7236 | 0.8690 |
| LDA (1 component) | logistic regression | 0.7970 | 0.7354 | 0.8783 |
| Original | decision tree | 0.8401 | 0.8109 | 0.8389 |
| PCA | decision tree | 0.8113 | 0.7775 | 0.8100 |

Original features outperform PCA/LDA on validation for these models.

---

## 4. High-priority review findings

### 4.1 Classification keeps duplicate rows (leakage risk)

`src/classification/classification.py::load_classification_splits` calls:

```python
dataset = clean_common(load_h2(), False)
```

This keeps all 25,902 exact duplicate rows, giving 78,899 rows instead of 53,043. Because duplicates are not removed before splitting, identical booking records can appear in both training and validation/test partitions. This can inflate validation metrics (e.g. XGBoost ROC-AUC 0.9347 with duplicates vs 0.8754 on the deduplicated split used earlier).

It also conflicts with the M1 report and regression/clustering, which drop exact duplicates first.

**Recommendation:** switch classification to `clean_common(load_h2())` (or `drop_duplicates=True`), regenerate the classification splits, and rerun baselines, tuning, and `pca_lda_comparison`. Keep the `drop_duplicates` flag documented and use `True` for all supervised tasks unless there is a justified reason.

### 4.2 Stale "latest" metric files

Classification writes timestamped runs under `outputs/classification/runs/<run_id>/`, but the committed `outputs/classification/<model>/*_latest_metrics.json` files are not produced by `train_classification`/`tune_classification`. They can become stale after reruns.

**Recommendation:** either generate/update latest copies in code or remove the duplicated "latest" files and point documentation at `runs/` and explicit `--run-id`. This PR fixes artifact lookup so evaluate/predict work without manually copying artifacts.

### 4.3 Split reuse can hide stale data

`load_classification_splits(force_recreate=False)` returns an existing saved split whenever `data/processed/splits/classification_splits.joblib.gz` exists. After changing cleaning rules or data, old splits can silently persist.

**Recommendation:** document `--force-recreate`/removing saved splits, or include a cleaning/config version in the split filename; add a CLI flag to `prepare --task classification --force`.

---

## 5. Remaining gaps and risks

### Regression
- `linear_regression` is actually `SGDRegressor`, not `sklearn.linear_model.LinearRegression`; rename or document to avoid confusion.
- Full tuning runs (`--cv 5 --n-iter 30`) should be executed before final reporting; committed tuned metrics are smoke-test outputs.
- No residual/error analysis plots or feature-importance report yet.

### Classification
- Full tuning runs and final locked-test evaluation still need to be run at the chosen budget.
- Class imbalance has no explicit handling (`class_weight`, `scale_pos_weight`, or threshold tuning); default threshold 0.5 may not be optimal for cancellation detection.
- No automated tests/CI.
- `evaluate` writes to a new run folder each time; outputs can proliferate and need a clear "final run" convention.

### Clustering
- All tuned algorithms select k=2 (family vs non-family); silhouettes are modest (0.14–0.30), so segments are descriptive rather than sharply separated.
- Agglomerative has no native scikit-learn `predict`; saved artifacts now store centroid prototypes and `predict_cluster()` assigns new bookings to the nearest centroid in transformed feature space. This fallback is an approximation and should be described as such in the report.
- Sampling (5k Agglomerative, 20k GMM) is documented and appropriate but scores are not measured on the full data for those algorithms.

### Project-wide
- Dashboard is static with hardcoded M1 numbers and no live inference form; wire it to current outputs JSON or update numbers before the demo.
- `docs/MILESTONE1_REPORT.md` is historical; final report should use current M2 metric files and clearly separate M1 vs M2.
- No tests or CI workflow; add at least smoke tests for imports/CLI/split shapes.
- Team contribution risk: ensure every member has meaningful commits from their own GitHub account.
- `data/H2.csv` is large and stored in the repo; fine for this course but note data provenance/version.

---

## 6. Recommended order of work

1. Fix classification duplicate handling and rerun classification baselines/tuning/PCA-LDA; update latest outputs.
2. Decide final tuning budgets and generate final validation/test metrics for regression and classification.
3. Add class-imbalance/threshold analysis for classification and residual/feature importance review for regression.
4. Update dashboard and final report with consistent current metrics.
5. Add smoke tests/CI and clean up stale/duplicate output files.
