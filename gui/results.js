window.dashboardData = {
  "generated_at": "2026-12-19T17:46:09+00:00",
  "dataset": {
    "summary": {
      "rows": 79330,
      "columns": 31,
      "duplicate_rows": 25902,
      "duplicate_percentage": 32.65095172066053,
      "missing_cells": 28,
      "ADR_min": 0.0,
      "ADR_max": 5400.0,
      "cancellation_rate": 0.41726963317786464,
      "column_types": {
        "IsCanceled": "numeric",
        "LeadTime": "numeric",
        "ArrivalDateYear": "numeric",
        "ArrivalDateMonth": "categorical/text",
        "ArrivalDateWeekNumber": "numeric",
        "ArrivalDateDayOfMonth": "numeric",
        "StaysInWeekendNights": "numeric",
        "StaysInWeekNights": "numeric",
        "Adults": "numeric",
        "Children": "numeric",
        "Babies": "numeric",
        "Meal": "categorical/text",
        "Country": "categorical/text",
        "MarketSegment": "categorical/text",
        "DistributionChannel": "categorical/text",
        "IsRepeatedGuest": "numeric",
        "PreviousCancellations": "numeric",
        "PreviousBookingsNotCanceled": "numeric",
        "ReservedRoomType": "categorical/text",
        "AssignedRoomType": "categorical/text",
        "BookingChanges": "numeric",
        "DepositType": "categorical/text",
        "Agent": "categorical/text",
        "Company": "categorical/text",
        "DaysInWaitingList": "numeric",
        "CustomerType": "categorical/text",
        "ADR": "numeric",
        "RequiredCarParkingSpaces": "numeric",
        "TotalOfSpecialRequests": "numeric",
        "ReservationStatus": "categorical/text",
        "ReservationStatusDate": "categorical/text"
      }
    },
    "missing": [
      {
        "name": "Country",
        "missing_count": 24
      },
      {
        "name": "Children",
        "missing_count": 4
      },
      {
        "name": "IsCanceled",
        "missing_count": 0
      },
      {
        "name": "ArrivalDateMonth",
        "missing_count": 0
      },
      {
        "name": "ArrivalDateWeekNumber",
        "missing_count": 0
      },
      {
        "name": "LeadTime",
        "missing_count": 0
      },
      {
        "name": "ArrivalDateYear",
        "missing_count": 0
      },
      {
        "name": "StaysInWeekendNights",
        "missing_count": 0
      },
      {
        "name": "ArrivalDateDayOfMonth",
        "missing_count": 0
      },
      {
        "name": "Adults",
        "missing_count": 0
      },
      {
        "name": "StaysInWeekNights",
        "missing_count": 0
      },
      {
        "name": "Babies",
        "missing_count": 0
      },
      {
        "name": "Meal",
        "missing_count": 0
      },
      {
        "name": "MarketSegment",
        "missing_count": 0
      },
      {
        "name": "DistributionChannel",
        "missing_count": 0
      },
      {
        "name": "IsRepeatedGuest",
        "missing_count": 0
      },
      {
        "name": "PreviousCancellations",
        "missing_count": 0
      },
      {
        "name": "PreviousBookingsNotCanceled",
        "missing_count": 0
      },
      {
        "name": "ReservedRoomType",
        "missing_count": 0
      },
      {
        "name": "AssignedRoomType",
        "missing_count": 0
      },
      {
        "name": "BookingChanges",
        "missing_count": 0
      },
      {
        "name": "DepositType",
        "missing_count": 0
      },
      {
        "name": "Agent",
        "missing_count": 0
      },
      {
        "name": "Company",
        "missing_count": 0
      },
      {
        "name": "DaysInWaitingList",
        "missing_count": 0
      },
      {
        "name": "CustomerType",
        "missing_count": 0
      },
      {
        "name": "ADR",
        "missing_count": 0
      },
      {
        "name": "RequiredCarParkingSpaces",
        "missing_count": 0
      },
      {
        "name": "TotalOfSpecialRequests",
        "missing_count": 0
      },
      {
        "name": "ReservationStatus",
        "missing_count": 0
      },
      {
        "name": "ReservationStatusDate",
        "missing_count": 0
      }
    ],
    "cardinality": [
      {
        "name": "ADR",
        "unique_values": 5405
      },
      {
        "name": "ReservationStatusDate",
        "unique_values": 864
      },
      {
        "name": "LeadTime",
        "unique_values": 453
      },
      {
        "name": "Agent",
        "unique_values": 224
      },
      {
        "name": "Company",
        "unique_values": 208
      },
      {
        "name": "Country",
        "unique_values": 166
      },
      {
        "name": "DaysInWaitingList",
        "unique_values": 115
      },
      {
        "name": "PreviousBookingsNotCanceled",
        "unique_values": 73
      },
      {
        "name": "ArrivalDateWeekNumber",
        "unique_values": 53
      },
      {
        "name": "ArrivalDateDayOfMonth",
        "unique_values": 31
      },
      {
        "name": "StaysInWeekNights",
        "unique_values": 29
      },
      {
        "name": "BookingChanges",
        "unique_values": 21
      },
      {
        "name": "StaysInWeekendNights",
        "unique_values": 14
      },
      {
        "name": "ArrivalDateMonth",
        "unique_values": 12
      },
      {
        "name": "PreviousCancellations",
        "unique_values": 10
      },
      {
        "name": "AssignedRoomType",
        "unique_values": 9
      },
      {
        "name": "ReservedRoomType",
        "unique_values": 8
      },
      {
        "name": "MarketSegment",
        "unique_values": 8
      },
      {
        "name": "TotalOfSpecialRequests",
        "unique_values": 6
      },
      {
        "name": "Adults",
        "unique_values": 5
      },
      {
        "name": "DistributionChannel",
        "unique_values": 5
      },
      {
        "name": "Babies",
        "unique_values": 5
      },
      {
        "name": "Children",
        "unique_values": 4
      },
      {
        "name": "RequiredCarParkingSpaces",
        "unique_values": 4
      },
      {
        "name": "CustomerType",
        "unique_values": 4
      },
      {
        "name": "Meal",
        "unique_values": 4
      },
      {
        "name": "ArrivalDateYear",
        "unique_values": 3
      },
      {
        "name": "ReservationStatus",
        "unique_values": 3
      },
      {
        "name": "DepositType",
        "unique_values": 3
      },
      {
        "name": "IsCanceled",
        "unique_values": 2
      },
      {
        "name": "IsRepeatedGuest",
        "unique_values": 2
      }
    ],
    "numeric_summary": [
      {
        "name": "IsCanceled",
        "count": 79330.0,
        "mean": 0.4172696332,
        "std": 0.4931112973,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 1.0,
        "99%": 1.0,
        "max": 1.0
      },
      {
        "name": "LeadTime",
        "count": 79330.0,
        "mean": 109.7357241901,
        "std": 110.9485257637,
        "min": 0.0,
        "1%": 0.0,
        "25%": 23.0,
        "50%": 74.0,
        "75%": 163.0,
        "99%": 461.0,
        "max": 629.0
      },
      {
        "name": "ArrivalDateYear",
        "count": 79330.0,
        "mean": 2016.1742846338,
        "std": 0.6991813252,
        "min": 2015.0,
        "1%": 2015.0,
        "25%": 2016.0,
        "50%": 2016.0,
        "75%": 2017.0,
        "99%": 2017.0,
        "max": 2017.0
      },
      {
        "name": "ArrivalDateWeekNumber",
        "count": 79330.0,
        "mean": 27.1774486323,
        "std": 13.3985228918,
        "min": 1.0,
        "1%": 2.0,
        "25%": 17.0,
        "50%": 27.0,
        "75%": 38.0,
        "99%": 53.0,
        "max": 53.0
      },
      {
        "name": "ArrivalDateDayOfMonth",
        "count": 79330.0,
        "mean": 15.7866254885,
        "std": 8.7284505457,
        "min": 1.0,
        "1%": 1.0,
        "25%": 8.0,
        "50%": 16.0,
        "75%": 23.0,
        "99%": 31.0,
        "max": 31.0
      },
      {
        "name": "StaysInWeekendNights",
        "count": 79330.0,
        "mean": 0.7951846716,
        "std": 0.8850263828,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 1.0,
        "75%": 2.0,
        "99%": 2.0,
        "max": 16.0
      },
      {
        "name": "StaysInWeekNights",
        "count": 79330.0,
        "mean": 2.1829572671,
        "std": 1.4564161862,
        "min": 0.0,
        "1%": 0.0,
        "25%": 1.0,
        "50%": 2.0,
        "75%": 3.0,
        "99%": 6.0,
        "max": 41.0
      },
      {
        "name": "Adults",
        "count": 79330.0,
        "mean": 1.8509769318,
        "std": 0.5092923076,
        "min": 0.0,
        "1%": 1.0,
        "25%": 2.0,
        "50%": 2.0,
        "75%": 2.0,
        "99%": 3.0,
        "max": 4.0
      },
      {
        "name": "Children",
        "count": 79326.0,
        "mean": 0.0913697905,
        "std": 0.37217687,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 2.0,
        "max": 3.0
      },
      {
        "name": "Babies",
        "count": 79330.0,
        "mean": 0.0049413841,
        "std": 0.0843233415,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 0.0,
        "max": 10.0
      },
      {
        "name": "IsRepeatedGuest",
        "count": 79330.0,
        "mean": 0.0256145216,
        "std": 0.1579833299,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 1.0,
        "max": 1.0
      },
      {
        "name": "PreviousCancellations",
        "count": 79330.0,
        "mean": 0.0797428463,
        "std": 0.4154722143,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 1.0,
        "max": 21.0
      },
      {
        "name": "PreviousBookingsNotCanceled",
        "count": 79330.0,
        "mean": 0.132371108,
        "std": 1.693410601,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 3.0,
        "max": 72.0
      },
      {
        "name": "BookingChanges",
        "count": 79330.0,
        "mean": 0.1873692172,
        "std": 0.6086203136,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 2.0,
        "max": 21.0
      },
      {
        "name": "DaysInWaitingList",
        "count": 79330.0,
        "mean": 3.2267742342,
        "std": 20.8708899962,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 91.0,
        "max": 391.0
      },
      {
        "name": "ADR",
        "count": 79330.0,
        "mean": 105.3044653977,
        "std": 43.6029538371,
        "min": 0.0,
        "1%": 0.0,
        "25%": 79.2,
        "50%": 99.9,
        "75%": 126.0,
        "99%": 228.0,
        "max": 5400.0
      },
      {
        "name": "RequiredCarParkingSpaces",
        "count": 79330.0,
        "mean": 0.02436657,
        "std": 0.154919473,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 0.0,
        "99%": 1.0,
        "max": 3.0
      },
      {
        "name": "TotalOfSpecialRequests",
        "count": 79330.0,
        "mean": 0.5469179377,
        "std": 0.7807762224,
        "min": 0.0,
        "1%": 0.0,
        "25%": 0.0,
        "50%": 0.0,
        "75%": 1.0,
        "99%": 3.0,
        "max": 5.0
      }
    ],
    "plots": {
      "overview": "outputs/eda_overview.png"
    }
  },
  "sample_booking": {
    "LeadTime": 159,
    "ArrivalDateYear": 2017,
    "ArrivalDateWeekNumber": 21,
    "ArrivalDateDayOfMonth": 22,
    "StaysInWeekendNights": 1,
    "StaysInWeekNights": 2,
    "Adults": 1,
    "Children": 0.0,
    "Babies": 0,
    "IsRepeatedGuest": 0,
    "PreviousCancellations": 0,
    "PreviousBookingsNotCanceled": 0,
    "RequiredCarParkingSpaces": 0,
    "TotalOfSpecialRequests": 0,
    "ADR": 126.0,
    "ArrivalDateMonth": "May",
    "Meal": "BB",
    "Country": "CYP",
    "MarketSegment": "Online TA",
    "DistributionChannel": "TA/TO",
    "ReservedRoomType": "A",
    "DepositType": "No Deposit",
    "CustomerType": "Transient"
  },
  "field_sets": {
    "regression_numeric": [
      "LeadTime",
      "ArrivalDateYear",
      "ArrivalDateWeekNumber",
      "ArrivalDateDayOfMonth",
      "StaysInWeekendNights",
      "StaysInWeekNights",
      "Adults",
      "Children",
      "Babies",
      "IsRepeatedGuest",
      "PreviousCancellations",
      "PreviousBookingsNotCanceled",
      "RequiredCarParkingSpaces",
      "TotalOfSpecialRequests"
    ],
    "regression_categorical": [
      "ArrivalDateMonth",
      "Meal",
      "Country",
      "MarketSegment",
      "DistributionChannel",
      "ReservedRoomType",
      "DepositType",
      "CustomerType"
    ],
    "classification_numeric": [
      "LeadTime",
      "ArrivalDateYear",
      "ArrivalDateWeekNumber",
      "ArrivalDateDayOfMonth",
      "StaysInWeekendNights",
      "StaysInWeekNights",
      "Adults",
      "Children",
      "Babies",
      "IsRepeatedGuest",
      "PreviousCancellations",
      "PreviousBookingsNotCanceled"
    ],
    "classification_categorical": [
      "ArrivalDateMonth",
      "Meal",
      "Country",
      "MarketSegment",
      "DistributionChannel",
      "ReservedRoomType",
      "CustomerType"
    ]
  },
  "regression": {
    "validation": [
      {
        "task": "regression",
        "mode": "train",
        "model": "linear_regression",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 16.079015994251705,
        "MSE": 487.1692696473447,
        "RMSE": 22.071911327461986,
        "R2": 0.6850028275046235,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/linear_regression/baseline.joblib.gz",
        "evaluation_set": "validation",
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "tune",
        "model": "linear_regression",
        "variant": "tuned",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "cv_folds": 5,
        "n_iter": 30,
        "best_params": {
          "model__alpha": 0.00012172958098369953,
          "model__epsilon": 4.544383960336017,
          "model__eta0": 0.0011756010900231862,
          "model__l1_ratio": 0.28093450968738076,
          "model__learning_rate": "constant",
          "model__loss": "squared_error",
          "model__penalty": null,
          "model__power_t": 0.5010984903770198,
          "pca__n_components": null
        },
        "best_cv_neg_mse": -499.25415558832157,
        "MAE": 16.078529106721067,
        "MSE": 488.122775253387,
        "RMSE": 22.093500746902627,
        "R2": 0.6843863034572852,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/linear_regression/tuned.joblib.gz",
        "evaluation_set": "validation",
        "cv_rmse": 22.343995962860394,
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "train",
        "model": "hist_gradient_boosting",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 12.00054518027332,
        "MSE": 312.09576215597673,
        "RMSE": 17.66623225693517,
        "R2": 0.7982030297229401,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/hist_gradient_boosting/baseline.joblib.gz",
        "evaluation_set": "validation",
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "tune",
        "model": "hist_gradient_boosting",
        "variant": "tuned",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "cv_folds": 5,
        "n_iter": 30,
        "best_params": {
          "model__l2_regularization": 0.0017154588872240115,
          "model__learning_rate": 0.08052166473456371,
          "model__max_bins": 128,
          "model__max_iter": 262,
          "model__max_leaf_nodes": 115,
          "model__min_samples_leaf": 65,
          "pca__n_components": null
        },
        "best_cv_neg_mse": -352.55564719251686,
        "MAE": 12.233237514709328,
        "MSE": 321.84017216488826,
        "RMSE": 17.939904463649974,
        "R2": 0.7919024237699729,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/hist_gradient_boosting/tuned.joblib.gz",
        "evaluation_set": "validation",
        "cv_rmse": 18.776465247551705,
        "artifact_exists": false
      },
      {
        "task": "regression",
        "mode": "train",
        "model": "random_forest",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 10.262910347224445,
        "MSE": 274.4252440901843,
        "RMSE": 16.565785344805853,
        "R2": 0.8225602858482091,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/random_forest/baseline.joblib.gz",
        "evaluation_set": "validation",
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "tune",
        "model": "random_forest",
        "variant": "tuned",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "cv_folds": 5,
        "n_iter": 30,
        "best_params": {
          "model__max_depth": 20,
          "model__max_features": 0.3,
          "model__max_samples": 0.6,
          "model__min_samples_leaf": 4,
          "model__min_samples_split": 13,
          "model__n_estimators": 126,
          "pca__n_components": null
        },
        "best_cv_neg_mse": -401.7148670348944,
        "MAE": 13.518995445927269,
        "MSE": 380.4618762976037,
        "RMSE": 19.50543196900811,
        "R2": 0.753998409294608,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/random_forest/tuned.joblib.gz",
        "evaluation_set": "validation",
        "cv_rmse": 20.042825824591063,
        "artifact_exists": false
      }
    ],
    "test": [
      {
        "task": "regression",
        "mode": "evaluate",
        "model": "linear_regression",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 15.977309339719556,
        "MSE": 508.63337993052403,
        "RMSE": 22.552901807317923,
        "R2": 0.6782285120696402,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/linear_regression/baseline.joblib.gz",
        "evaluation_set": "test",
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "evaluate",
        "model": "hist_gradient_boosting",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 11.90429095371982,
        "MSE": 330.3232935262845,
        "RMSE": 18.174798307719524,
        "R2": 0.791030982531017,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/hist_gradient_boosting/baseline.joblib.gz",
        "evaluation_set": "test",
        "artifact_exists": true
      },
      {
        "task": "regression",
        "mode": "evaluate",
        "model": "random_forest",
        "variant": "baseline",
        "random_state": 42,
        "split_rows": {
          "train": 33484,
          "validation": 8372,
          "test": 10464
        },
        "MAE": 10.316999260824927,
        "MSE": 301.06703239053905,
        "RMSE": 17.3512833067338,
        "R2": 0.8095390691969252,
        "features": [
          "LeadTime",
          "ArrivalDateYear",
          "ArrivalDateWeekNumber",
          "ArrivalDateDayOfMonth",
          "StaysInWeekendNights",
          "StaysInWeekNights",
          "Adults",
          "Children",
          "Babies",
          "IsRepeatedGuest",
          "PreviousCancellations",
          "PreviousBookingsNotCanceled",
          "RequiredCarParkingSpaces",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "Country",
          "MarketSegment",
          "DistributionChannel",
          "ReservedRoomType",
          "DepositType",
          "CustomerType"
        ],
        "artifact_path": "artifacts/regression/random_forest/baseline.joblib.gz",
        "evaluation_set": "test",
        "artifact_exists": true
      }
    ],
    "leader": {
      "task": "regression",
      "mode": "train",
      "model": "random_forest",
      "variant": "baseline",
      "random_state": 42,
      "split_rows": {
        "train": 33484,
        "validation": 8372,
        "test": 10464
      },
      "MAE": 10.262910347224445,
      "MSE": 274.4252440901843,
      "RMSE": 16.565785344805853,
      "R2": 0.8225602858482091,
      "features": [
        "LeadTime",
        "ArrivalDateYear",
        "ArrivalDateWeekNumber",
        "ArrivalDateDayOfMonth",
        "StaysInWeekendNights",
        "StaysInWeekNights",
        "Adults",
        "Children",
        "Babies",
        "IsRepeatedGuest",
        "PreviousCancellations",
        "PreviousBookingsNotCanceled",
        "RequiredCarParkingSpaces",
        "TotalOfSpecialRequests",
        "ArrivalDateMonth",
        "Meal",
        "Country",
        "MarketSegment",
        "DistributionChannel",
        "ReservedRoomType",
        "DepositType",
        "CustomerType"
      ],
      "artifact_path": "artifacts/regression/random_forest/baseline.joblib.gz",
      "evaluation_set": "validation",
      "artifact_exists": true
    },
    "selection_status": "finalized",
    "selection_criterion": "Lowest validation RMSE (tie-break: higher validation R2) across baseline and tuned models",
    "selected": {
      "model": "random_forest",
      "variant": "baseline",
      "validation_rmse": 16.565785344805853,
      "validation_mae": 10.262910347224445,
      "validation_r2": 0.8225602858482091,
      "criterion": "Lowest validation RMSE (tie-break: higher validation R2) across baseline and tuned models"
    },
    "plots": {}
  },
  "classification": {
    "validation": [
      {
        "run_id": "20261218_162707",
        "model": "logistic_regression",
        "variant": "baseline",
        "evaluation_set": "validation",
        "training_time_seconds": 1.3367635,
        "cv_f1_mean": 0.4235617103,
        "cv_f1_std": 0.0044218399,
        "artifact_path": "artifacts/classification/logistic_regression/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.73356974,
        "precision": 0.6246438746,
        "recall": 0.3367895545,
        "f1": 0.4376247505,
        "roc_auc": 0.7560782251,
        "average_precision": 0.5805263685,
        "confusion_matrix": [
          [
            5329,
            527
          ],
          [
            1727,
            877
          ]
        ],
        "cv_folds": null,
        "n_iter": null,
        "best_params": null,
        "artifact_exists": true
      },
      {
        "run_id": "20261218_162738",
        "model": "logistic_regression",
        "variant": "tuned",
        "evaluation_set": "validation",
        "training_time_seconds": 110.4871827,
        "cv_f1_mean": 0.4259547277,
        "cv_f1_std": 0.0039632579,
        "artifact_path": "artifacts/classification/logistic_regression/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7349881797,
        "precision": 0.6281869688,
        "recall": 0.3406298003,
        "f1": 0.4417330677,
        "roc_auc": 0.7552167601,
        "average_precision": 0.5809776366,
        "confusion_matrix": [
          [
            5331,
            525
          ],
          [
            1717,
            887
          ]
        ],
        "cv_folds": 5.0,
        "n_iter": 20.0,
        "best_params": {
          "model__C": 4.5705630998014515,
          "model__solver": "lbfgs"
        },
        "artifact_exists": true
      },
      {
        "run_id": "20261218_162707",
        "model": "decision_tree",
        "variant": "baseline",
        "evaluation_set": "validation",
        "training_time_seconds": 0.893698,
        "cv_f1_mean": 0.5054589266,
        "cv_f1_std": 0.010783636,
        "artifact_path": "artifacts/classification/decision_tree/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.7092198582,
        "precision": 0.5281030445,
        "recall": 0.5195852535,
        "f1": 0.5238095238,
        "roc_auc": 0.6594699438,
        "average_precision": 0.425036517,
        "confusion_matrix": [
          [
            4647,
            1209
          ],
          [
            1251,
            1353
          ]
        ],
        "cv_folds": null,
        "n_iter": null,
        "best_params": null,
        "artifact_exists": true
      },
      {
        "run_id": "20261218_162738",
        "model": "decision_tree",
        "variant": "tuned",
        "evaluation_set": "validation",
        "training_time_seconds": 67.4358662,
        "cv_f1_mean": 0.505528302,
        "cv_f1_std": 0.0111137177,
        "artifact_path": "artifacts/classification/decision_tree/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7196217494,
        "precision": 0.5522993688,
        "recall": 0.4704301075,
        "f1": 0.5080879303,
        "roc_auc": 0.7252092003,
        "average_precision": 0.538474614,
        "confusion_matrix": [
          [
            4863,
            993
          ],
          [
            1379,
            1225
          ]
        ],
        "cv_folds": 5.0,
        "n_iter": 20.0,
        "best_params": {
          "model__criterion": "entropy",
          "model__max_depth": null,
          "model__min_samples_leaf": 6,
          "model__min_samples_split": 3
        },
        "artifact_exists": true
      },
      {
        "run_id": "20261218_162707",
        "model": "xgboost",
        "variant": "baseline",
        "evaluation_set": "validation",
        "training_time_seconds": 2.6697486,
        "cv_f1_mean": 0.4907082471,
        "cv_f1_std": 0.0074636912,
        "artifact_path": "artifacts/classification/xgboost/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.7594562648,
        "precision": 0.6928813559,
        "recall": 0.3924731183,
        "f1": 0.5011032116,
        "roc_auc": 0.8164851075,
        "average_precision": 0.6716595551,
        "confusion_matrix": [
          [
            5403,
            453
          ],
          [
            1582,
            1022
          ]
        ],
        "cv_folds": null,
        "n_iter": null,
        "best_params": null,
        "artifact_exists": true
      },
      {
        "run_id": "20261218_162738",
        "model": "xgboost",
        "variant": "tuned",
        "evaluation_set": "validation",
        "training_time_seconds": 336.5000232,
        "cv_f1_mean": 0.5400225337,
        "cv_f1_std": 0.0122415752,
        "artifact_path": "artifacts/classification/xgboost/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7546099291,
        "precision": 0.6329305136,
        "recall": 0.482718894,
        "f1": 0.5477124183,
        "roc_auc": 0.8113468442,
        "average_precision": 0.66277009,
        "confusion_matrix": [
          [
            5127,
            729
          ],
          [
            1347,
            1257
          ]
        ],
        "cv_folds": 5.0,
        "n_iter": 20.0,
        "best_params": {
          "model__colsample_bytree": 1.0,
          "model__learning_rate": 0.18631003721334807,
          "model__max_depth": 9,
          "model__min_child_weight": 5,
          "model__n_estimators": 266,
          "model__subsample": 0.8
        },
        "artifact_exists": true
      }
    ],
    "test": [
      {
        "model": "logistic_regression",
        "variant": "baseline",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/logistic_regression/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.7295490916,
        "precision": 0.5950173812,
        "recall": 0.3208372384,
        "f1": 0.4168865435,
        "roc_auc": 0.7493311256,
        "average_precision": 0.5558785313,
        "confusion_matrix": [
          [
            6723,
            699
          ],
          [
            2174,
            1027
          ]
        ],
        "artifact_exists": true
      },
      {
        "model": "logistic_regression",
        "variant": "tuned",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/logistic_regression/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7301139038,
        "precision": 0.5964203233,
        "recall": 0.3227116526,
        "f1": 0.4188120819,
        "roc_auc": 0.7490085371,
        "average_precision": 0.5565372697,
        "confusion_matrix": [
          [
            6723,
            699
          ],
          [
            2168,
            1033
          ]
        ],
        "artifact_exists": true
      },
      {
        "model": "decision_tree",
        "variant": "baseline",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/decision_tree/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.7040384072,
        "precision": 0.5089034677,
        "recall": 0.5089034677,
        "f1": 0.5089034677,
        "roc_auc": 0.6520102516,
        "average_precision": 0.4100434996,
        "confusion_matrix": [
          [
            5850,
            1572
          ],
          [
            1572,
            1629
          ]
        ],
        "artifact_exists": true
      },
      {
        "model": "decision_tree",
        "variant": "tuned",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/decision_tree/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7132636732,
        "precision": 0.5277479413,
        "recall": 0.4604810997,
        "f1": 0.4918251585,
        "roc_auc": 0.7170303742,
        "average_precision": 0.5054982236,
        "confusion_matrix": [
          [
            6103,
            1319
          ],
          [
            1727,
            1474
          ]
        ],
        "artifact_exists": true
      },
      {
        "model": "xgboost",
        "variant": "baseline",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/xgboost/baseline_20261218_162707.joblib.gz",
        "accuracy": 0.7590134614,
        "precision": 0.6769740475,
        "recall": 0.3830053108,
        "f1": 0.4892258579,
        "roc_auc": 0.8083437741,
        "average_precision": 0.6481912227,
        "confusion_matrix": [
          [
            6837,
            585
          ],
          [
            1975,
            1226
          ]
        ],
        "artifact_exists": true
      },
      {
        "model": "xgboost",
        "variant": "tuned",
        "evaluation_set": "test",
        "artifact_path": "artifacts/classification/xgboost/tuned_20261218_162738.joblib.gz",
        "accuracy": 0.7544949638,
        "precision": 0.6163201255,
        "recall": 0.49078413,
        "f1": 0.5464347826,
        "roc_auc": 0.803399171,
        "average_precision": 0.6430419608,
        "confusion_matrix": [
          [
            6444,
            978
          ],
          [
            1630,
            1571
          ]
        ],
        "artifact_exists": true
      }
    ],
    "selected": {
      "model": "xgboost",
      "variant": "tuned",
      "validation_f1": 0.5477124183006536,
      "criterion": "Maximum validation F1, then ROC AUC, across baseline and tuned models"
    },
    "selected_test": {
      "model": "xgboost",
      "variant": "tuned",
      "evaluation_set": "test",
      "artifact_path": "artifacts/classification/xgboost/tuned_20261218_162738.joblib.gz",
      "accuracy": 0.7544949638,
      "precision": 0.6163201255,
      "recall": 0.49078413,
      "f1": 0.5464347826,
      "roc_auc": 0.803399171,
      "average_precision": 0.6430419608,
      "confusion_matrix": [
        [
          6444,
          978
        ],
        [
          1630,
          1571
        ]
      ],
      "artifact_exists": true
    },
    "pca_lda": [
      {
        "model": "logistic_regression",
        "representation": "original",
        "cv_and_fit_seconds": 6.7741792,
        "components": 204,
        "cv_f1_mean": 0.4235617103,
        "cv_f1_std": 0.0044218399,
        "accuracy": 0.73356974,
        "precision": 0.6246438746,
        "recall": 0.3367895545,
        "f1": 0.4376247505,
        "roc_auc": 0.7560782251,
        "average_precision": 0.5805263685,
        "confusion_matrix": [
          [
            5329,
            527
          ],
          [
            1727,
            877
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      },
      {
        "model": "logistic_regression",
        "representation": "pca",
        "cv_and_fit_seconds": 1.6445525,
        "components": 30,
        "cv_f1_mean": 0.3718275788,
        "cv_f1_std": 0.0093356173,
        "accuracy": 0.7192671395,
        "precision": 0.5933170334,
        "recall": 0.2795698925,
        "f1": 0.3800574263,
        "roc_auc": 0.7392844617,
        "average_precision": 0.5475550238,
        "confusion_matrix": [
          [
            5357,
            499
          ],
          [
            1876,
            728
          ]
        ],
        "explained_variance": 0.9500071407,
        "artifact_exists": true
      },
      {
        "model": "logistic_regression",
        "representation": "lda",
        "cv_and_fit_seconds": 6.714261,
        "components": 1,
        "cv_f1_mean": 0.4241553051,
        "cv_f1_std": 0.0061237151,
        "accuracy": 0.7299054374,
        "precision": 0.6108408617,
        "recall": 0.3375576037,
        "f1": 0.4348256245,
        "roc_auc": 0.7498051679,
        "average_precision": 0.5704093962,
        "confusion_matrix": [
          [
            5296,
            560
          ],
          [
            1725,
            879
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      },
      {
        "model": "decision_tree",
        "representation": "original",
        "cv_and_fit_seconds": 5.8162723,
        "components": 204,
        "cv_f1_mean": 0.5054589266,
        "cv_f1_std": 0.010783636,
        "accuracy": 0.7092198582,
        "precision": 0.5281030445,
        "recall": 0.5195852535,
        "f1": 0.5238095238,
        "roc_auc": 0.6594699438,
        "average_precision": 0.425036517,
        "confusion_matrix": [
          [
            4647,
            1209
          ],
          [
            1251,
            1353
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      },
      {
        "model": "decision_tree",
        "representation": "pca",
        "cv_and_fit_seconds": 11.2368714,
        "components": 30,
        "cv_f1_mean": 0.473298727,
        "cv_f1_std": 0.0062322865,
        "accuracy": 0.6764775414,
        "precision": 0.4745892243,
        "recall": 0.4769585253,
        "f1": 0.4757709251,
        "roc_auc": 0.6245391508,
        "average_precision": 0.3899226574,
        "confusion_matrix": [
          [
            4481,
            1375
          ],
          [
            1362,
            1242
          ]
        ],
        "explained_variance": 0.9500071407,
        "artifact_exists": true
      },
      {
        "model": "decision_tree",
        "representation": "lda",
        "cv_and_fit_seconds": 7.475274,
        "components": 1,
        "cv_f1_mean": 0.4241036702,
        "cv_f1_std": 0.0074095177,
        "accuracy": 0.6505910165,
        "precision": 0.4299920446,
        "recall": 0.4151305684,
        "f1": 0.422430637,
        "roc_auc": 0.5873793628,
        "average_precision": 0.3600591822,
        "confusion_matrix": [
          [
            4423,
            1433
          ],
          [
            1523,
            1081
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      },
      {
        "model": "xgboost",
        "representation": "original",
        "cv_and_fit_seconds": 14.4121388,
        "components": 204,
        "cv_f1_mean": 0.4907082471,
        "cv_f1_std": 0.0074636912,
        "accuracy": 0.7594562648,
        "precision": 0.6928813559,
        "recall": 0.3924731183,
        "f1": 0.5011032116,
        "roc_auc": 0.8164851075,
        "average_precision": 0.6716595551,
        "confusion_matrix": [
          [
            5403,
            453
          ],
          [
            1582,
            1022
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      },
      {
        "model": "xgboost",
        "representation": "pca",
        "cv_and_fit_seconds": 14.3372192,
        "components": 30,
        "cv_f1_mean": 0.476072099,
        "cv_f1_std": 0.0048022696,
        "accuracy": 0.743498818,
        "precision": 0.6435185185,
        "recall": 0.373655914,
        "f1": 0.4727891156,
        "roc_auc": 0.7887771703,
        "average_precision": 0.6299459975,
        "confusion_matrix": [
          [
            5317,
            539
          ],
          [
            1631,
            973
          ]
        ],
        "explained_variance": 0.9500071407,
        "artifact_exists": true
      },
      {
        "model": "xgboost",
        "representation": "lda",
        "cv_and_fit_seconds": 8.4620912,
        "components": 1,
        "cv_f1_mean": 0.4056397469,
        "cv_f1_std": 0.0163034106,
        "accuracy": 0.7312056738,
        "precision": 0.6384228188,
        "recall": 0.2922427035,
        "f1": 0.4009483667,
        "roc_auc": 0.747129095,
        "average_precision": 0.5659885486,
        "confusion_matrix": [
          [
            5425,
            431
          ],
          [
            1843,
            761
          ]
        ],
        "explained_variance": null,
        "artifact_exists": true
      }
    ],
    "audit": {
      "valid_missing": {
        "Children": 4,
        "Country": 16,
        "Agent": 8002,
        "Company": 75258
      },
      "raw": 79330,
      "raw_duplicates": 25902,
      "invalid": 431,
      "valid_duplicates": 25856,
      "retained": 53043,
      "groups": 49893,
      "conflicting_groups": 432,
      "rows": {
        "train": 33960,
        "validation": 8460,
        "test": 10623
      },
      "cancellations": {
        "train": 10217,
        "validation": 2604,
        "test": 3201
      },
      "overlap": 0
    },
    "plots": {
      "confusion_matrix": "outputs/classification/confusion_matrix.png",
      "roc_curve": "outputs/classification/roc_curve.png",
      "precision_recall_curve": "outputs/classification/precision_recall_curve.png",
      "model_comparison": "outputs/classification/model_comparison.png",
      "pca_lda_comparison": "outputs/classification/pca_lda_comparison.png"
    }
  },
  "clustering": {
    "comparison": [
      {
        "task": "clustering",
        "algorithm": "agglomerative",
        "variant": "baseline",
        "configuration": {
          "compute_distances": false,
          "compute_full_tree": "auto",
          "connectivity": null,
          "distance_threshold": null,
          "linkage": "ward",
          "memory": null,
          "metric": "euclidean",
          "n_clusters": 8
        },
        "rows_total": 53043,
        "rows_fitted": 5000,
        "sample_size": 5000,
        "transformed_features": 41,
        "n_clusters": 8,
        "min_cluster_size": 36,
        "min_cluster_fraction": 0.0072,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.10249966387733093,
        "davies_bouldin": 1.9456517519914902,
        "inertia": null,
        "bic": null,
        "aic": null,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "artifact_path": "artifacts/clustering/agglomerative/baseline.joblib.gz"
      },
      {
        "task": "clustering",
        "algorithm": "agglomerative",
        "variant": "tuned",
        "configuration": {
          "compute_distances": false,
          "compute_full_tree": "auto",
          "connectivity": null,
          "distance_threshold": null,
          "linkage": "ward",
          "memory": null,
          "metric": "euclidean",
          "n_clusters": 2
        },
        "rows_total": 53043,
        "rows_fitted": 5000,
        "sample_size": 5000,
        "transformed_features": 41,
        "n_clusters": 2,
        "min_cluster_size": 482,
        "min_cluster_fraction": 0.0964,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.2954005186117852,
        "davies_bouldin": 1.4847101300874717,
        "inertia": null,
        "bic": null,
        "aic": null,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "best_search": {
          "params": {
            "n_clusters": 2,
            "linkage": "ward"
          },
          "n_clusters": 2,
          "silhouette": 0.2954005186117852,
          "davies_bouldin": 1.4847101300874717,
          "min_cluster_size": 482,
          "min_cluster_fraction": 0.0964,
          "valid": true
        },
        "artifact_path": "artifacts/clustering/agglomerative/tuned.joblib.gz"
      },
      {
        "task": "clustering",
        "algorithm": "gmm",
        "variant": "baseline",
        "configuration": {
          "covariance_type": "diag",
          "init_params": "kmeans",
          "max_iter": 200,
          "means_init": null,
          "n_components": 8,
          "n_init": 3,
          "precisions_init": null,
          "random_state": 42,
          "reg_covar": 1e-06,
          "tol": 0.001,
          "verbose": 0,
          "verbose_interval": 10,
          "warm_start": false,
          "weights_init": null
        },
        "rows_total": 53043,
        "rows_fitted": 20000,
        "sample_size": 20000,
        "transformed_features": 41,
        "n_clusters": 8,
        "min_cluster_size": 199,
        "min_cluster_fraction": 0.00995,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.051233569765697165,
        "davies_bouldin": 3.1813265269083137,
        "inertia": null,
        "bic": -3283416.6497978764,
        "aic": -3288656.662045208,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "artifact_path": "artifacts/clustering/gmm/baseline.joblib.gz"
      },
      {
        "task": "clustering",
        "algorithm": "gmm",
        "variant": "tuned",
        "configuration": {
          "covariance_type": "tied",
          "init_params": "kmeans",
          "max_iter": 200,
          "means_init": null,
          "n_components": 2,
          "n_init": 3,
          "precisions_init": null,
          "random_state": 42,
          "reg_covar": 1e-06,
          "tol": 0.001,
          "verbose": 0,
          "verbose_interval": 10,
          "warm_start": false,
          "weights_init": null
        },
        "rows_total": 53043,
        "rows_fitted": 20000,
        "sample_size": 20000,
        "transformed_features": 41,
        "n_clusters": 2,
        "min_cluster_size": 5856,
        "min_cluster_fraction": 0.2928,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.13850610288835175,
        "davies_bouldin": 2.7880009694111276,
        "inertia": null,
        "bic": -1396855.9731915267,
        "aic": -1404316.865441121,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "best_search": {
          "params": {
            "n_components": 2,
            "covariance_type": "tied"
          },
          "n_clusters": 2,
          "silhouette": 0.13850610288835175,
          "davies_bouldin": 2.7880009694111276,
          "min_cluster_size": 5856,
          "min_cluster_fraction": 0.2928,
          "valid": true,
          "bic": -1396855.9731915267,
          "aic": -1404316.865441121
        },
        "artifact_path": "artifacts/clustering/gmm/tuned.joblib.gz"
      },
      {
        "task": "clustering",
        "algorithm": "kmeans",
        "variant": "baseline",
        "configuration": {
          "algorithm": "lloyd",
          "copy_x": true,
          "init": "k-means++",
          "max_iter": 300,
          "n_clusters": 8,
          "n_init": 10,
          "random_state": 42,
          "tol": 0.0001,
          "verbose": 0
        },
        "rows_total": 53043,
        "rows_fitted": 53043,
        "sample_size": null,
        "transformed_features": 41,
        "n_clusters": 8,
        "min_cluster_size": 3133,
        "min_cluster_fraction": 0.059065286654223934,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.12793810452206075,
        "davies_bouldin": 1.9364171597638933,
        "inertia": 256411.8457197194,
        "bic": null,
        "aic": null,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "artifact_path": "artifacts/clustering/kmeans/baseline.joblib.gz"
      },
      {
        "task": "clustering",
        "algorithm": "kmeans",
        "variant": "tuned",
        "configuration": {
          "algorithm": "lloyd",
          "copy_x": true,
          "init": "k-means++",
          "max_iter": 300,
          "n_clusters": 2,
          "n_init": 10,
          "random_state": 42,
          "tol": 0.0001,
          "verbose": 0
        },
        "rows_total": 53043,
        "rows_fitted": 53043,
        "sample_size": null,
        "transformed_features": 41,
        "n_clusters": 2,
        "min_cluster_size": 5223,
        "min_cluster_fraction": 0.09846728126237204,
        "min_cluster_fraction_constraint": 0.05,
        "silhouette": 0.29569620759167947,
        "davies_bouldin": 1.4888630819921946,
        "inertia": 393470.8521106496,
        "bic": null,
        "aic": null,
        "features": [
          "TotalNights",
          "Adults",
          "HasKids",
          "LeadTimeLog",
          "ADR",
          "TotalOfSpecialRequests",
          "ArrivalDateMonth",
          "Meal",
          "MarketSegment",
          "CustomerType",
          "ReservedRoomType"
        ],
        "outcome_used_for_fitting": false,
        "random_state": 42,
        "best_search": {
          "params": {
            "n_clusters": 2
          },
          "n_clusters": 2,
          "silhouette": 0.29569620759167947,
          "davies_bouldin": 1.4888630819921946,
          "min_cluster_size": 5223,
          "min_cluster_fraction": 0.09846728126237204,
          "valid": true,
          "inertia": 393470.8521106496
        },
        "artifact_path": "artifacts/clustering/kmeans/tuned.joblib.gz"
      }
    ],
    "leader": {
      "task": "clustering",
      "algorithm": "kmeans",
      "variant": "tuned",
      "configuration": {
        "algorithm": "lloyd",
        "copy_x": true,
        "init": "k-means++",
        "max_iter": 300,
        "n_clusters": 2,
        "n_init": 10,
        "random_state": 42,
        "tol": 0.0001,
        "verbose": 0
      },
      "rows_total": 53043,
      "rows_fitted": 53043,
      "sample_size": null,
      "transformed_features": 41,
      "n_clusters": 2,
      "min_cluster_size": 5223,
      "min_cluster_fraction": 0.09846728126237204,
      "min_cluster_fraction_constraint": 0.05,
      "silhouette": 0.29569620759167947,
      "davies_bouldin": 1.4888630819921946,
      "inertia": 393470.8521106496,
      "bic": null,
      "aic": null,
      "features": [
        "TotalNights",
        "Adults",
        "HasKids",
        "LeadTimeLog",
        "ADR",
        "TotalOfSpecialRequests",
        "ArrivalDateMonth",
        "Meal",
        "MarketSegment",
        "CustomerType",
        "ReservedRoomType"
      ],
      "outcome_used_for_fitting": false,
      "random_state": 42,
      "best_search": {
        "params": {
          "n_clusters": 2
        },
        "n_clusters": 2,
        "silhouette": 0.29569620759167947,
        "davies_bouldin": 1.4888630819921946,
        "min_cluster_size": 5223,
        "min_cluster_fraction": 0.09846728126237204,
        "valid": true,
        "inertia": 393470.8521106496
      },
      "artifact_path": "artifacts/clustering/kmeans/tuned.joblib.gz"
    },
    "selection_criterion": "Highest tuned Silhouette (tie-break: lower Davies-Bouldin)",
    "profiles": {
      "kmeans/baseline": [
        {
          "cluster": 0,
          "size": 5434,
          "share": 0.102445186,
          "mean_nights": 3.1774015458,
          "mean_adults": 1.9276775856,
          "kids_share": 0.0012881855,
          "mean_ADR": 113.5542510121,
          "mean_special_requests": 2.2506440927,
          "posthoc_cancel_rate": 0.2191755613
        },
        {
          "cluster": 1,
          "size": 4666,
          "share": 0.0879663669,
          "mean_nights": 3.2781825975,
          "mean_adults": 2.8321903129,
          "kids_share": 0.0,
          "mean_ADR": 163.7092156022,
          "mean_special_requests": 0.8711958851,
          "posthoc_cancel_rate": 0.3879125589
        },
        {
          "cluster": 2,
          "size": 6819,
          "share": 0.1285560771,
          "mean_nights": 1.9448599501,
          "mean_adults": 0.9932541428,
          "kids_share": 0.0073324534,
          "mean_ADR": 92.9830825634,
          "mean_special_requests": 0.3955125385,
          "posthoc_cancel_rate": 0.1736324974
        },
        {
          "cluster": 3,
          "size": 13964,
          "share": 0.2632581113,
          "mean_nights": 3.1175164709,
          "mean_adults": 1.969994271,
          "kids_share": 0.0,
          "mean_ADR": 107.4572787167,
          "mean_special_requests": 0.5381695789,
          "posthoc_cancel_rate": 0.4182898883
        },
        {
          "cluster": 4,
          "size": 5083,
          "share": 0.0958279132,
          "mean_nights": 3.2250639386,
          "mean_adults": 1.9047806414,
          "kids_share": 1.0,
          "mean_ADR": 152.2423844187,
          "mean_special_requests": 0.9931143026,
          "posthoc_cancel_rate": 0.3332677553
        },
        {
          "cluster": 5,
          "size": 7862,
          "share": 0.1482193692,
          "mean_nights": 2.9687102518,
          "mean_adults": 1.7830068685,
          "kids_share": 0.0002543882,
          "mean_ADR": 82.190690664,
          "mean_special_requests": 0.1700585093,
          "posthoc_cancel_rate": 0.2467565505
        },
        {
          "cluster": 6,
          "size": 3133,
          "share": 0.0590652867,
          "mean_nights": 8.1844877115,
          "mean_adults": 1.8889243537,
          "kids_share": 0.0220236195,
          "mean_ADR": 104.587685924,
          "mean_special_requests": 0.578040217,
          "posthoc_cancel_rate": 0.4433450367
        },
        {
          "cluster": 7,
          "size": 6082,
          "share": 0.1146616896,
          "mean_nights": 2.0802367642,
          "mean_adults": 2.0182505755,
          "kids_share": 0.0014797764,
          "mean_ADR": 108.5649967116,
          "mean_special_requests": 0.5060835252,
          "posthoc_cancel_rate": 0.1599802696
        }
      ],
      "kmeans/tuned": [
        {
          "cluster": 0,
          "size": 47820,
          "share": 0.9015327187,
          "mean_nights": 3.1344207445,
          "mean_adults": 1.8825595985,
          "kids_share": 0.0,
          "mean_ADR": 107.4157032622,
          "mean_special_requests": 0.6820158929,
          "posthoc_cancel_rate": 0.2983479716
        },
        {
          "cluster": 1,
          "size": 5223,
          "share": 0.0984672813,
          "mean_nights": 3.3497989661,
          "mean_adults": 1.884166188,
          "kids_share": 0.9994256175,
          "mean_ADR": 150.6574631438,
          "mean_special_requests": 0.9892781926,
          "posthoc_cancel_rate": 0.3360137852
        }
      ],
      "agglomerative/baseline": [
        {
          "cluster": 0,
          "size": 1996,
          "share": 0.3992,
          "mean_nights": 3.2870741483,
          "mean_adults": 2.0300601202,
          "kids_share": 0.0,
          "mean_ADR": 97.9490581162,
          "mean_special_requests": 0.5075150301,
          "posthoc_cancel_rate": 0.3411823647
        },
        {
          "cluster": 1,
          "size": 482,
          "share": 0.0964,
          "mean_nights": 3.5020746888,
          "mean_adults": 1.9004149378,
          "kids_share": 1.0,
          "mean_ADR": 148.13406639,
          "mean_special_requests": 1.0663900415,
          "posthoc_cancel_rate": 0.3319502075
        },
        {
          "cluster": 2,
          "size": 726,
          "share": 0.1452,
          "mean_nights": 1.8553719008,
          "mean_adults": 1.5041322314,
          "kids_share": 0.0,
          "mean_ADR": 91.8550826446,
          "mean_special_requests": 0.5110192837,
          "posthoc_cancel_rate": 0.108815427
        },
        {
          "cluster": 3,
          "size": 473,
          "share": 0.0946,
          "mean_nights": 3.3974630021,
          "mean_adults": 2.0,
          "kids_share": 0.0,
          "mean_ADR": 137.2980972516,
          "mean_special_requests": 0.6152219873,
          "posthoc_cancel_rate": 0.399577167
        },
        {
          "cluster": 4,
          "size": 540,
          "share": 0.108,
          "mean_nights": 2.8351851852,
          "mean_adults": 1.0,
          "kids_share": 0.0,
          "mean_ADR": 96.3561111111,
          "mean_special_requests": 0.3796296296,
          "posthoc_cancel_rate": 0.2962962963
        },
        {
          "cluster": 5,
          "size": 383,
          "share": 0.0766,
          "mean_nights": 3.5404699739,
          "mean_adults": 1.9895561358,
          "kids_share": 0.0,
          "mean_ADR": 116.6549608355,
          "mean_special_requests": 2.1671018277,
          "posthoc_cancel_rate": 0.2088772846
        },
        {
          "cluster": 6,
          "size": 36,
          "share": 0.0072,
          "mean_nights": 14.5,
          "mean_adults": 1.7777777778,
          "kids_share": 0.0277777778,
          "mean_ADR": 114.0980555556,
          "mean_special_requests": 0.4722222222,
          "posthoc_cancel_rate": 0.6111111111
        },
        {
          "cluster": 7,
          "size": 364,
          "share": 0.0728,
          "mean_nights": 3.5494505495,
          "mean_adults": 3.0164835165,
          "kids_share": 0.0,
          "mean_ADR": 160.6226648352,
          "mean_special_requests": 1.0769230769,
          "posthoc_cancel_rate": 0.4065934066
        }
      ],
      "agglomerative/tuned": [
        {
          "cluster": 0,
          "size": 4518,
          "share": 0.9036,
          "mean_nights": 3.1465250111,
          "mean_adults": 1.8933156264,
          "kids_share": 0.0002213369,
          "mean_ADR": 107.6627799911,
          "mean_special_requests": 0.6903497123,
          "posthoc_cancel_rate": 0.3007968127
        },
        {
          "cluster": 1,
          "size": 482,
          "share": 0.0964,
          "mean_nights": 3.5020746888,
          "mean_adults": 1.9004149378,
          "kids_share": 1.0,
          "mean_ADR": 148.13406639,
          "mean_special_requests": 1.0663900415,
          "posthoc_cancel_rate": 0.3319502075
        }
      ],
      "gmm/baseline": [
        {
          "cluster": 0,
          "size": 3911,
          "share": 0.073732632,
          "mean_nights": 2.3106622347,
          "mean_adults": 1.0,
          "kids_share": 0.0,
          "mean_ADR": 83.2068294554,
          "mean_special_requests": 0.2290974175,
          "posthoc_cancel_rate": 0.1541805165
        },
        {
          "cluster": 1,
          "size": 12585,
          "share": 0.237260336,
          "mean_nights": 3.0742947954,
          "mean_adults": 1.8777910211,
          "kids_share": 0.0,
          "mean_ADR": 101.1460603894,
          "mean_special_requests": 0.8732618196,
          "posthoc_cancel_rate": 0.3413587604
        },
        {
          "cluster": 2,
          "size": 4102,
          "share": 0.0773334842,
          "mean_nights": 3.361287177,
          "mean_adults": 1.9770843491,
          "kids_share": 1.0,
          "mean_ADR": 161.6150414432,
          "mean_special_requests": 0.9802535349,
          "posthoc_cancel_rate": 0.3637250122
        },
        {
          "cluster": 3,
          "size": 1344,
          "share": 0.0253379334,
          "mean_nights": 3.740327381,
          "mean_adults": 1.9888392857,
          "kids_share": 0.4337797619,
          "mean_ADR": 116.9036979167,
          "mean_special_requests": 0.7894345238,
          "posthoc_cancel_rate": 0.2321428571
        },
        {
          "cluster": 4,
          "size": 24576,
          "share": 0.4633222103,
          "mean_nights": 3.3663330078,
          "mean_adults": 2.0175374349,
          "kids_share": 0.0,
          "mean_ADR": 118.7277246094,
          "mean_special_requests": 0.7246500651,
          "posthoc_cancel_rate": 0.318359375
        },
        {
          "cluster": 5,
          "size": 4909,
          "share": 0.0925475558,
          "mean_nights": 2.8231819108,
          "mean_adults": 1.9150539825,
          "kids_share": 0.0,
          "mean_ADR": 89.787192911,
          "mean_special_requests": 0.3283764514,
          "posthoc_cancel_rate": 0.2391525769
        },
        {
          "cluster": 6,
          "size": 535,
          "share": 0.0100861565,
          "mean_nights": 3.2485981308,
          "mean_adults": 1.1457943925,
          "kids_share": 1.0,
          "mean_ADR": 99.2862990654,
          "mean_special_requests": 1.0168224299,
          "posthoc_cancel_rate": 0.2859813084
        },
        {
          "cluster": 7,
          "size": 1081,
          "share": 0.0203796919,
          "mean_nights": 2.3256244218,
          "mean_adults": 1.7964847364,
          "kids_share": 0.0,
          "mean_ADR": 86.3628584644,
          "mean_special_requests": 0.7844588344,
          "posthoc_cancel_rate": 0.1554116559
        }
      ],
      "gmm/tuned": [
        {
          "cluster": 0,
          "size": 37579,
          "share": 0.7084629452,
          "mean_nights": 3.0262912797,
          "mean_adults": 1.7935016898,
          "kids_share": 0.0,
          "mean_ADR": 100.4757308603,
          "mean_special_requests": 0.6475957317,
          "posthoc_cancel_rate": 0.2846004417
        },
        {
          "cluster": 1,
          "size": 15464,
          "share": 0.2915370548,
          "mean_nights": 3.4699301604,
          "mean_adults": 2.0995214692,
          "kids_share": 0.3375581997,
          "mean_ADR": 138.8854998707,
          "mean_special_requests": 0.8694386963,
          "posthoc_cancel_rate": 0.3444774961
        }
      ]
    },
    "search_top": {
      "kmeans": [
        {
          "n_clusters": 2,
          "silhouette": 0.2956962076,
          "davies_bouldin": 1.488863082,
          "min_cluster_size": 5223,
          "min_cluster_fraction": 0.0984672813,
          "valid": true,
          "selected": true,
          "param_n_clusters": 2,
          "inertia": 393470.8521106496
        },
        {
          "n_clusters": 3,
          "silhouette": 0.1583864622,
          "davies_bouldin": 1.9661251469,
          "min_cluster_size": 5193,
          "min_cluster_fraction": 0.0979017024,
          "valid": true,
          "selected": false,
          "param_n_clusters": 3,
          "inertia": 343144.5260135517
        },
        {
          "n_clusters": 6,
          "silhouette": 0.1353620107,
          "davies_bouldin": 1.8685737884,
          "min_cluster_size": 3221,
          "min_cluster_fraction": 0.060724318,
          "valid": true,
          "selected": false,
          "param_n_clusters": 6,
          "inertia": 278480.098022857
        },
        {
          "n_clusters": 5,
          "silhouette": 0.1331629231,
          "davies_bouldin": 1.9888919205,
          "min_cluster_size": 5192,
          "min_cluster_fraction": 0.0978828498,
          "valid": true,
          "selected": false,
          "param_n_clusters": 5,
          "inertia": 294355.2998607146
        },
        {
          "n_clusters": 4,
          "silhouette": 0.1331345395,
          "davies_bouldin": 2.0338991757,
          "min_cluster_size": 5191,
          "min_cluster_fraction": 0.0978639971,
          "valid": true,
          "selected": false,
          "param_n_clusters": 4,
          "inertia": 313776.0803896752
        }
      ],
      "agglomerative": [
        {
          "n_clusters": 2,
          "silhouette": 0.2954005186,
          "davies_bouldin": 1.4847101301,
          "min_cluster_size": 482,
          "min_cluster_fraction": 0.0964,
          "valid": true,
          "selected": true,
          "param_n_clusters": 2,
          "param_linkage": "ward"
        },
        {
          "n_clusters": 3,
          "silhouette": 0.1636925802,
          "davies_bouldin": 1.9897187299,
          "min_cluster_size": 482,
          "min_cluster_fraction": 0.0964,
          "valid": true,
          "selected": false,
          "param_n_clusters": 3,
          "param_linkage": "ward"
        },
        {
          "n_clusters": 6,
          "silhouette": 0.1188683837,
          "davies_bouldin": 2.0904951024,
          "min_cluster_size": 419,
          "min_cluster_fraction": 0.0838,
          "valid": true,
          "selected": false,
          "param_n_clusters": 6,
          "param_linkage": "ward"
        },
        {
          "n_clusters": 5,
          "silhouette": 0.1140689394,
          "davies_bouldin": 2.2510295794,
          "min_cluster_size": 482,
          "min_cluster_fraction": 0.0964,
          "valid": true,
          "selected": false,
          "param_n_clusters": 5,
          "param_linkage": "ward"
        },
        {
          "n_clusters": 4,
          "silhouette": 0.113868691,
          "davies_bouldin": 2.3135536024,
          "min_cluster_size": 482,
          "min_cluster_fraction": 0.0964,
          "valid": true,
          "selected": false,
          "param_n_clusters": 4,
          "param_linkage": "ward"
        }
      ],
      "gmm": [
        {
          "n_clusters": 2,
          "silhouette": 0.1385061029,
          "davies_bouldin": 2.7880009694,
          "min_cluster_size": 5856,
          "min_cluster_fraction": 0.2928,
          "valid": true,
          "selected": true,
          "param_n_components": 2,
          "param_covariance_type": "tied",
          "bic": -1396855.9731915267,
          "aic": -1404316.865441121
        },
        {
          "n_clusters": 3,
          "silhouette": 0.1272893851,
          "davies_bouldin": 2.3636507366,
          "min_cluster_size": 2040,
          "min_cluster_fraction": 0.102,
          "valid": true,
          "selected": false,
          "param_n_components": 3,
          "param_covariance_type": "diag",
          "bic": -1405255.984021941,
          "aic": -1407216.0489349698
        },
        {
          "n_clusters": 3,
          "silhouette": 0.126248927,
          "davies_bouldin": 2.2323531437,
          "min_cluster_size": 2040,
          "min_cluster_fraction": 0.102,
          "valid": true,
          "selected": false,
          "param_n_components": 3,
          "param_covariance_type": "tied",
          "bic": -1710745.1130191882,
          "aic": -1718537.9517459888
        },
        {
          "n_clusters": 5,
          "silhouette": 0.0934854316,
          "davies_bouldin": 2.6927584488,
          "min_cluster_size": 1541,
          "min_cluster_fraction": 0.07705,
          "valid": true,
          "selected": false,
          "param_n_components": 5,
          "param_covariance_type": "tied",
          "bic": -1771472.5128627543,
          "aic": -1779929.2445439682
        },
        {
          "n_clusters": 4,
          "silhouette": 0.090747634,
          "davies_bouldin": 2.1945291465,
          "min_cluster_size": 1100,
          "min_cluster_fraction": 0.055,
          "valid": true,
          "selected": false,
          "param_n_components": 4,
          "param_covariance_type": "tied",
          "bic": -1742627.2973753342,
          "aic": -1750752.0825793413
        }
      ]
    },
    "plots": {
      "kmeans": {
        "selection": "outputs/clustering/kmeans/selection.png",
        "baseline_pca": "outputs/clustering/kmeans/baseline_pca.png",
        "tuned_pca": "outputs/clustering/kmeans/tuned_pca.png"
      },
      "agglomerative": {
        "selection": "outputs/clustering/agglomerative/selection.png",
        "baseline_pca": "outputs/clustering/agglomerative/baseline_pca.png",
        "tuned_pca": "outputs/clustering/agglomerative/tuned_pca.png",
        "dendrogram": "outputs/clustering/agglomerative/dendrogram.png"
      },
      "gmm": {
        "selection": "outputs/clustering/gmm/selection.png",
        "baseline_pca": "outputs/clustering/gmm/baseline_pca.png",
        "tuned_pca": "outputs/clustering/gmm/tuned_pca.png"
      }
    }
  }
};
window.report = {"winner": {"model": "xgboost", "variant": "tuned", "evaluation_set": "test", "accuracy": 0.7544949638, "precision": 0.6163201255, "recall": 0.49078413, "f1": 0.5464347826, "roc_auc": 0.803399171, "average_precision": 0.6430419608, "confusion_matrix": [[6444, 978], [1630, 1571]]}, "rows": 10623, "validation": [{"model": "logistic_regression", "variant": "baseline", "f1": 0.4376247505}, {"model": "logistic_regression", "variant": "tuned", "f1": 0.4417330677}, {"model": "decision_tree", "variant": "baseline", "f1": 0.5238095238}, {"model": "decision_tree", "variant": "tuned", "f1": 0.5080879303}, {"model": "xgboost", "variant": "baseline", "f1": 0.5011032116}, {"model": "xgboost", "variant": "tuned", "f1": 0.5477124183}]};
