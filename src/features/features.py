"""Features that are available at booking creation time."""

REGRESSION_NUMERIC = [
    "LeadTime", "ArrivalDateYear", "ArrivalDateWeekNumber", "ArrivalDateDayOfMonth",
    "StaysInWeekendNights", "StaysInWeekNights", "Adults", "Children", "Babies",
    "IsRepeatedGuest", "PreviousCancellations", "PreviousBookingsNotCanceled",
    "RequiredCarParkingSpaces", "TotalOfSpecialRequests",
]
REGRESSION_CATEGORICAL = [
    "ArrivalDateMonth", "Meal", "Country", "MarketSegment", "DistributionChannel",
    "ReservedRoomType", "DepositType", "CustomerType",
]

CLASSIFICATION_NUMERIC = REGRESSION_NUMERIC + ["ADR"]
CLASSIFICATION_CATEGORICAL = REGRESSION_CATEGORICAL

FUTURE_OR_OUTCOME_COLUMNS = [
    "IsCanceled", "AssignedRoomType", "BookingChanges", "DaysInWaitingList",
    "ReservationStatus", "ReservationStatusDate",
]

ID_COLUMNS = ["Agent", "Company"]
