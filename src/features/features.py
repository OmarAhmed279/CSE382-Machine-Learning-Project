"""Features that are available at booking creation time."""

REGRESSION_NUMERIC = [
    "LeadTime", "ArrivalDateYear", "ArrivalDateWeekNumber", "ArrivalDateDayOfMonth",
    "StaysInWeekendNights", "StaysInWeekNights", "Adults", "Children", "Babies",
    "IsRepeatedGuest", "PreviousCancellations", "PreviousBookingsNotCanceled",
    "RequiredCarParkingSpaces", "TotalOfSpecialRequests"
]
REGRESSION_CATEGORICAL = [
    "ArrivalDateMonth", "Meal", "Country", "MarketSegment", "DistributionChannel",
    "ReservedRoomType", "DepositType", "CustomerType",
]

CLASSIFICATION_NUMERIC = [c for c in REGRESSION_NUMERIC if c not in {"RequiredCarParkingSpaces", "TotalOfSpecialRequests"}]
CLASSIFICATION_CATEGORICAL = [c for c in REGRESSION_CATEGORICAL if c != "DepositType"]

CLUSTERING_NUMERIC = ["TotalNights", "Adults", "HasKids", "LeadTimeLog", "ADR", "TotalOfSpecialRequests"]
CLUSTERING_CATEGORICAL = ["ArrivalDateMonth", "Meal", "MarketSegment", "CustomerType", "ReservedRoomType"]

FUTURE_OR_OUTCOME_COLUMNS = [
    "IsCanceled", "AssignedRoomType", "BookingChanges", "DaysInWaitingList",
    "ReservationStatus", "ReservationStatusDate",
]

ID_COLUMNS = ["Agent", "Company"]


