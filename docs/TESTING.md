# CSE382 testing report

This report describes the tested local ZIP exports before integration with the newer upstream regression and clustering code. The current repository retains the team�s additional changes, including nearest-centroid assignment for agglomerative clustering.

17 December 2026 · Windows x64 · CPython 3.11.15 · H2 City Hotel

**Task B passed the executed checks.** Tuned XGBoost won by validation F1 (0.5519). On 10,623 held-out bookings it achieved 74.98% accuracy, 60.88% precision, 47.45% recall, 0.5334 F1, 0.8033 ROC-AUC and 0.6415 average precision. It missed 1,682 of 3,201 cancellations.

## Inputs and scope

The classification export was tested against CSE382_Project_Description_Milestones.pdf. The original repository and the export were compared before local testing.

## Executed checks

| Status | Check | Observed result |
|---|---|---|
| FAIL · original | Original main.py --help | ImportError for run_classification_baseline. Original manifest omitted SciPy and XGBoost. The Colab export already fixed these. |
| FAIL · prior split | Export's row split | 4,836 validation and 6,037 test rows shared predictors with training. Replaced with grouped partitions. |
| PASS | Environment and CLI | pip check, pinned requirements, uv lock --check, compileall and main.py --help succeeded. |
| PASS | analyze and prepare | 79,330 × 31 source, 53,043 retained. Train 33,960, validation 8,460, test 10,623. Zero shared predictor groups, including across each CV fold. |
| PASS | train and tune | Three baselines, 20 draws per family, five folds, all 300 candidate scores finite. F1 objective with seed 42. |
| PASS | reduce | Nine runs. PCA kept 30 of 204 dimensions and 95.0007% variance. Binary LDA used one dimension. |
| PASS | compare and finalize | Chose tuned XGBoost before scoring test. Saved six test matrices and six curves per chart, two comparison figures, CV searches and evaluation tables. |
| PASS | evaluate | Both baseline and tuned --model all runs exactly reproduced the six frozen test results. These checks did not change selection. |
| PASS | predict | All six baseline/tuned CLI combinations, PCA tree, LDA XGBoost and default winner succeeded. Sample class 0, probability 0.4109907746. |
| PASS | Unit checks | Four tests passed. Reloaded 15 classification pipelines, verified fitted training counts, PCA variance, LDA dimensions and probabilities. Missing headers and zero guests rejected. Unknown country and missing Children accepted. |
| PASS | Chrome | Headless Chrome navigated all five panels and showed six validation rows. Local GUI returned HTTP 200 and 41.10% for sample_booking.csv. CLI browser launching was intercepted to avoid opening tabs. The browser loaded the actual pages. |
| PASS | main.py all | Separate working copy ran EDA, supervised baselines, clustering and the dashboard launch path with exit code 0. |
| PASS | Regression | Prepare and all baselines succeeded. Validation RMSE was 27.5933 for SGD, 21.0694 for histogram boosting and 20.7291 for random forest. Tuned SGD RMSE was 22.1321 and the saved model predicted ADR 118.2500. |
| PASS | Clustering | Baseline → tuned silhouette was .1279 → .2957 for K-Means, .1025 → .2954 for agglomerative and .0512 → .1385 for GMM. K-Means and GMM both assigned sample cluster 0. Agglomerative has no out-of-sample predict method. |
| PASS | ZIP integrity | Both archives passed CRC and extraction checks. Demo contained 25 fitted pipelines. Submission contained no fitted models, saved splits, bytecode or build metadata. |

## Results by classifier

| Model | Baseline validation F1 | Tuned validation F1 | Baseline test F1 | Tuned test F1 |
|---|---:|---:|---:|---:|
| Logistic regression | .4382 | .4415 | .4169 | .4193 |
| Decision tree | .5238 | .5081 | .5089 | .4918 |
| XGBoost | .4965 | .5519 | .4806 | .5334 |

The selected model produced 6,446 true negatives, 976 false positives, 1,682 false negatives and 1,519 true positives. The separate classification report in docs/CLASSIFICATION.md covers assumptions, leakage, model settings and interpretation. Full tables and plots are under outputs/classification/.

## Modified and added files

- main.py, src/classification/classification.py and src/features/features.py cover command dispatch, grouped splits and CV, feature timing, search exports, reducers and inference.
- New src/classification/reporting.py and src/classification/dashboard.py cover selection, plots and loopback CSV prediction.
- gui/index.html, gui/app.js, gui/style.css and generated gui/results.js show the actual evaluation and prediction results.
- README.md, docs/MILESTONE1_REPORT.md, docs/CLASSIFICATION.md, docs/TESTING.md, pyproject.toml, uv.lock, requirements.txt, .gitignore and tests/test_classification.py cover setup, verification and reporting.
- Regenerated EDA, classification, regression baseline and linear tuning results, and clustering outputs. Demo adds artifacts/ and data/processed/. Regression, clustering and shared preprocessing source files are unchanged.

## Remaining issues

- The team must record the real pushed commit SHA before submission. The historical 88dd2e1 refers to Milestone 1. The archives do not create GitHub history.
- This is a classification completion and an integration check of the other tasks. Full regression tuning for random forest and histogram boosting, final regression selection and test evaluation were outside this run. The project still needs those for a complete team milestone. Ten convergence warnings occurred during the existing SGD search. Its estimator has no explicit random_state, so repeated SGD results can vary.
- The new split is disjoint by observed input vector. H2 has no reliable guest identifier or original booking snapshots. Earlier runs already used H2, so this is a newly partitioned internal test, not independent external validation.
- The regression and clustering GUI views remain labeled historical snapshots. Current metrics are in the outputs folders. Only classification has live browser inference. Regression inference is via CLI.
