# Milestone 1 Progress Report

## 1. Dataset and repository status

The project uses only `H2.csv` (City Hotel). The local file was checked byte-for-byte against the direct mirror in the specification and matches SHA-256 `6796F5B9B2B9E7281662B29730FC2880F8E614107D0D14D09BE2EDE1A6E605A4`. The loader verifies the expected 79,330 rows and all 31 source columns before any experiment runs. All commands use relative paths and random seed 42.

The merged repository has one shared source tree and one dataset copy. EDA and baseline commands are available through `main.py`. Generated outputs are stored in `outputs/`.

## 2. Data understanding and EDA

`python main.py analyze` reports:

- dimensions and column data types;
- exact duplicate count;
- missing values per column;
- numerical ranges, percentiles, and unusual ADR values;
- categorical cardinality;
- target balance and overview plots.

The raw data contains padded categorical strings, missing values represented as null-like text, exact duplicate rows, bookings with no guests or no nights, and extreme ADR values. Strings are trimmed. Exact duplicate rows and logically invalid zero-guest/zero-night rows are removed before modeling. Missing numerical and categorical feature values are imputed inside fitted pipelines.

The verified raw audit found 79,330 rows, 31 columns, 28 missing cells, 25,902 exact duplicate rows (32.65%), an ADR range of 0 to 5,400, and a cancellation rate of 41.73%. Exact duplicates are removed to avoid identical records crossing supervised splits and to avoid artificial density in clustering. Because the dataset has no booking identifier, some identical rows could represent real group bookings; this limitation must be discussed in the final report.

For ADR regression only, a fixed documented validity rule keeps `0.01 <= ADR <= 1000`. A fixed bound is used instead of calculating a target quantile on the full dataset.

## 3. Experimental protocol

Supervised data is split into 64% training, 16% validation, and 20% locked final test data. The classification split is stratified. Scalers, imputers, and encoders are fitted on training data only through scikit-learn pipelines. Validation results are used for Milestone 1 reporting; final test labels are not evaluated.

Milestone 2 will use cross-validation inside the training portion for hyperparameter search. The final test partition will be evaluated once after model selection.

## 4. Regression baseline

Target: `ADR`.

Prediction point: when the booking is created. Safe predictors include planned stay, party size, arrival date, reservation choices, channel/segment, previous booking history, and special requests. The outcome `IsCanceled` and later lifecycle fields are excluded.

Baseline model: Linear Regression with median imputation and scaling for numeric features, and most-frequent imputation plus one-hot encoding for categoricals.

After cleaning there are 52,320 usable rows: 33,484 training, 8,372 validation, and 10,464 locked final-test rows. Validation results are MAE 15.9999, MSE 484.5769, RMSE 22.0131, and R2 0.6867. The reproducible metrics are stored in `outputs/regression_baseline_metrics.json`.

## 5. Classification baseline

Target: `IsCanceled`.

Prediction point: immediately after the booking is created. `ADR`, `DepositType`, and `ReservedRoomType` are known at that time and are retained. `ReservationStatus`, `ReservationStatusDate`, `AssignedRoomType`, `BookingChanges`, and `DaysInWaitingList` are excluded because they reveal the outcome or change later. `Agent` and `Company` are excluded from this first baseline because they are high-cardinality identifiers.

Baseline model: Logistic Regression. It uses the same train-only preprocessing design as regression. Reported metrics include accuracy, precision, recall, F1, ROC-AUC, and a confusion matrix.

After cleaning there are 53,043 usable rows: 33,947 training, 8,487 validation, and 10,609 locked final-test rows. Validation results are accuracy 0.7661, precision 0.6633, recall 0.4581, F1 0.5419, and ROC-AUC 0.8089. The confusion matrix is `[[5328, 596], [1389, 1174]]`. The reproducible metrics are stored in `outputs/classification_baseline_metrics.json`.

## 6. Clustering baseline

Baseline algorithm: K-Means with the library-default baseline cluster count of eight and random seed 42. Features describe booking-time stay length, party composition, lead time, price, requests, month, meal, market segment, customer type, and reserved room type.

The outcome and later lifecycle fields are not used to fit or select clusters. `IsCanceled` is joined only after fitting as a clearly labelled post-hoc interpretation statistic. On 53,043 cleaned rows and 41 transformed features, the baseline silhouette score is 0.1153 (fixed 5,000-row metric sample), Davies-Bouldin index is 1.9957, and inertia is 264,135.31. Cluster profiles and a PCA projection are saved in `outputs/`. The low silhouette score means this default baseline is weak and gives a clear reason to optimize cluster count and compare other algorithms in Milestone 2.

## 7. Leakage audit

### Regression risks

- `IsCanceled`, `ReservationStatus`, and `ReservationStatusDate` are outcomes/future information.
- `AssignedRoomType`, `BookingChanges`, and `DaysInWaitingList` can change after booking creation.
- ADR-derived target cleaning must not learn a percentile from validation/test targets; the project uses a fixed domain rule.
- Imputation, encoding, and scaling are fitted only on training data.

### Classification risks

- `ReservationStatus` directly reveals cancellation and must never be a predictor.
- `ReservationStatusDate`, `AssignedRoomType`, `BookingChanges`, and `DaysInWaitingList` contain later lifecycle information.
- Concatenating train and validation/test rows before one-hot encoding exposes held-out category information. The corrected pipeline fits the encoder on training data only and ignores unseen categories safely.
- `DepositType` is strongly predictive but is retained because it is an actual booking-time input under the stated prediction point, not an outcome.

### Clustering risks

- Outcomes and post-booking fields could force artificial segments, so they are excluded from the clustering matrix.
- Cancellation rate is used only after clusters exist, for interpretation.
- Scaling and one-hot encoding are required so large numeric scales and category codes do not dominate Euclidean distance.

## 8. Team and contributions visible in Git history

| Student ID | Team member | GitHub | Milestone 1 contribution |
|---|---|---|---|
| 24P0475 | Abderrahman Khaled Ahmed Mohamed Sobhy | `abderrahmankhaled` | Classification EDA, feature decisions, preprocessing work, and the initial Logistic Regression baseline. |
| 24P0177 | Youssef Mohamed Wafaey Abouelseoud Hafez | `Wafaeyy` | Initial clustering preprocessing and exploratory analysis. |
| 24P0153 | SAIFELDIN AHMED MOHAMMED MOHAMMED SALEM | `0saiog` | K-Means implementation/evaluation, leakage review, fixes across task branches, final integration, reproducibility checks, and the HTML/CSS/JavaScript dashboard. |
| 22P0054 | Omar Abobakr Ebrahim Mohamed Mahmoud | Account to be confirmed | Joined the team shortly before the Milestone 1 deadline; no implementation commit is currently recorded. |

The table intentionally reports the current Git history without assigning work to a member who did not perform it. Omar should add his GitHub account and make any subsequent contribution through his own account so it is identifiable.

## 9. Milestone 2 plan

- Regression: evaluate at least three model families, baseline and tuned, using training-only CV.
- Classification: evaluate at least three model families, baseline and tuned, including an ensemble/boosting model.
- PCA/LDA: compare original, PCA, and LDA representations as required.
- Clustering: add Agglomerative Clustering and DBSCAN or GMM; optimize every selected algorithm with unsupervised criteria and add a dendrogram where practical.
- Build comparison tables including configuration, validation/CV score, runtime, and final selected models.
- Save complete fitted pipelines and build the required CLI prediction flow.
- Evaluate the locked supervised test set once after final selection.
