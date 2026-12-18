# Task B — Booking cancellation

**Deploy tuned XGBoost.** It had the highest validation F1 (0.5477) of the six candidates. At the default decision boundary it detected 1,571 of 3,201 cancellations on the held-out set. Its recall of 49.08% limits its usefulness as a sole trigger for intervention.

## Leakage audit

The question is whether a reservation will eventually be canceled, using the information assumed available when it enters the booking system. The positive label is IsCanceled = 1. The input contract uses 19 source fields.

| Information at booking | Fields | Rationale |
|---|---|---|
| Timing | LeadTime, ArrivalDateYear, ArrivalDateMonth, ArrivalDateWeekNumber, ArrivalDateDayOfMonth | The initial itinerary supplies dates and advance notice. |
| Stay and party | StaysInWeekendNights, StaysInWeekNights, Adults, Children, Babies | The request specifies planned nights and travelers. |
| Origin and terms | Meal, Country, MarketSegment, DistributionChannel, ReservedRoomType, CustomerType | The booking contains the initial product, origin, sales channel and customer category. |
| History | IsRepeatedGuest, PreviousCancellations, PreviousBookingsNotCanceled | Only prior bookings are assumed visible. |

The target and final ReservationStatus and ReservationStatusDate would reveal the outcome. AssignedRoomType, BookingChanges and DaysInWaitingList reflect later operations. The extract cannot guarantee initial values for ADR, DepositType, RequiredCarParkingSpaces or TotalOfSpecialRequests. We excluded these four fields, as well as sparse Agent and Company identifiers. The date and itinerary fields still assume that the recorded values match the original request. The extract lacks timestamped snapshots and a reliable guest ID. The evaluation measures generalization to new feature combinations within this historical population. It cannot establish performance on future periods or unseen guests.

H2 has 79,330 rows, 31 variables and 25,902 raw duplicate rows. We stripped padded strings, normalized NULL values, removed 431 records with no guests or no nights and dropped 25,856 remaining duplicate rows across all source columns. This leaves 53,043 observations. The counts overlap before filtering. Identical records may represent real group reservations, so deduplication changes the target population. The resulting test cancellation share is 30.13%.

The earlier export's split put 4,836 of 12,624 validation records and 6,037 of 15,780 test records on feature vectors also present in training. For the new split we grouped identical 19-field vectors without consulting labels. Among 49,893 groups, 432 contain both outcomes. Keeping these intact avoids choosing a label for ambiguous records. Two GroupShuffleSplit passes with seed 42 reserve 20% of groups for testing and 20% of the remainder for validation. No predictor group crosses a partition. We also checked the arrays after imputation, scaling and encoding and found zero shared vectors across partitions.

| Partition | Bookings | Canceled |
|---|---:|---:|
| Train | 33,960 | 10,217 |
| Validation | 8,460 | 2,604 |
| Test | 10,623 | 3,201 |

Before deduplication the valid rows have 4 missing Children, 16 missing Country, 8,002 missing Agent and 75,258 missing Company values after whitespace cleanup. The raw EDA tables precede string normalization. Training folds fit numeric medians and standardization, categorical modes and one-hot encoding with unseen values ignored. Medians limit the influence of unusual counts. LeadTime has a raw median of 74 days and maximum of 629. We kept long stays and unusual party sizes where the totals are valid. No target-based outlier rule was applied.

## Model comparison

Each baseline and reducer used the same five shuffled GroupKFold partitions as the searches. Each RandomizedSearchCV sampled 20 configurations and optimized mean cancellation F1 over the five training folds (300 candidate fits overall). All preprocessing and reduction took place inside the pipelines. Search winners were refit only on training. We selected the highest validation F1 across the original-space baseline and tuned models, with ROC-AUC as a tie breaker. We retained the default decision rule throughout and froze the choice before test scoring. The CV means for tuned models reflect the search and can be optimistic.

| Model | Version | CV F1 ± SD | Validation F1 | Validation AUC | Seconds |
|---|---|---:|---:|---:|---:|
| Logistic regression | Baseline | .4236 ± .0044 | .4376 | .7561 | 1.34 |
| Logistic regression | Tuned | .4260 ± .0040 | .4417 | .7552 | 110.49 |
| Decision tree | Baseline | .5055 ± .0108 | .5238 | .6595 | 0.89 |
| Decision tree | Tuned | .5055 ± .0111 | .5081 | .7252 | 67.44 |
| XGBoost | Baseline | .4907 ± .0075 | .5011 | .8165 | 2.67 |
| XGBoost | Tuned | .5400 ± .0122 | .5477 | .8113 | 336.50 |

Seconds measure a single baseline fit or a full search with refit. The logistic baseline uses C=1 and up to 1,000 iterations. The tree uses sklearn defaults. The XGBoost baseline uses 200 trees, depth 6 and learning rate 0.1.

- Logistic regression searched C log-uniformly from 0.001 to 100 with lbfgs. Best C was 4.5706.
- The tree searched gini or entropy, depths 4, 6, 10, 16, 25 or unrestricted, minimum split sizes 2-29 and minimum leaves 1-19. The winning CV setting used entropy, unrestricted depth, split size 3 and leaf size 6. Validation F1 declined despite a higher AUC.
- XGBoost searched 100-399 trees, depths 3-9, log-uniform learning rate 0.01-0.3, minimum child weight 1-9 and row and column fractions each from 0.6, 0.8 or 1.0. The best configuration used 266 trees, depth 9, learning rate 0.18631, child weight 5, row fraction 0.8 and all columns.

The [validation table](../outputs/classification/model_comparison.csv) includes precision, recall and confusion matrices. Each family's run stores a `search_results.csv` under `outputs/classification/runs/20261218_162738/<model>/` with all parameter draws and fold scores; the latest search run for these results is `20261218_162738`.

## Dimensionality reduction

PCA retained the smallest number of components exceeding 95% variance, reducing 204 encoded columns to 30 (95.0007%). For two classes, supervised LDA supplies one discriminant. These experiments kept baseline model settings fixed to isolate the representation change.

| Validation F1 | Original | PCA | LDA |
|---|---:|---:|---:|
| Logistic regression | .4376 | .3801 | .4348 |
| Decision tree | .5238 | .4758 | .4224 |
| XGBoost | .5011 | .4728 | .4009 |

All three performed best on original columns. Preserving most variance did not preserve all predictive information. LDA was close for logistic regression but restricted the trees to a single axis. See the [nine experiments](../outputs/classification/dimensionality_comparison.csv).

## Frozen test comparison

| Model | Version | Accuracy | Precision | Recall | F1 | ROC-AUC | Average precision |
|---|---|---:|---:|---:|---:|---:|---:|
| Logistic regression | Baseline | .7295 | .5950 | .3208 | .4169 | .7493 | .5559 |
| Logistic regression | Tuned | .7301 | .5964 | .3227 | .4188 | .7490 | .5565 |
| Decision tree | Baseline | .7040 | .5089 | .5089 | .5089 | .6520 | .4100 |
| Decision tree | Tuned | .7133 | .5277 | .4605 | .4918 | .7170 | .5055 |
| XGBoost | Baseline | .7590 | .6770 | .3830 | .4892 | .8083 | .6482 |
| **XGBoost** | **Tuned** | **.7545** | **.6163** | **.4908** | **.5464** | **.8034** | **.6430** |

Tuning XGBoost caught 345 more cancellations at the cost of 393 additional false alarms. The selected model correctly classified 6,444 kept bookings, flagged 978 kept bookings and missed 1,630 cancellations. Its F1 gain came from higher recall, while precision and ROC-AUC declined. Any threshold adjustment needs a new development evaluation. No model or threshold was changed after examining these results.

![Confusion matrices](../outputs/classification/confusion_matrix.png)
![ROC curves](../outputs/classification/roc_curve.png)
![Precision and recall](../outputs/classification/precision_recall_curve.png)

The [test CSV](../outputs/classification/final_test_comparison.csv) contains full precision. See the [README](../README.md) for reproduction and [Milestone 1](MILESTONE1_REPORT.md) for the other tasks' leakage assumptions.
