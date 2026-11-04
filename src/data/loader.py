"""Dataset loading and schema validation."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "H2.csv"

EXPECTED_COLUMNS = [
    "IsCanceled", "LeadTime", "ArrivalDateYear", "ArrivalDateMonth",
    "ArrivalDateWeekNumber", "ArrivalDateDayOfMonth", "StaysInWeekendNights",
    "StaysInWeekNights", "Adults", "Children", "Babies", "Meal", "Country",
    "MarketSegment", "DistributionChannel", "IsRepeatedGuest",
    "PreviousCancellations", "PreviousBookingsNotCanceled", "ReservedRoomType",
    "AssignedRoomType", "BookingChanges", "DepositType", "Agent", "Company",
    "DaysInWaitingList", "CustomerType", "ADR", "RequiredCarParkingSpaces",
    "TotalOfSpecialRequests", "ReservationStatus", "ReservationStatusDate",
]


def load_h2(path: str | Path | None = None) -> pd.DataFrame:
    data_path = Path(path) if path else DEFAULT_DATA_PATH
    if not data_path.exists():
        raise FileNotFoundError(f"H2.csv was not found at {data_path}")
    dataset = pd.read_csv(data_path, na_values=["NULL", " NULL", "NULL "])
    missing = [column for column in EXPECTED_COLUMNS if column not in dataset.columns]
    extra = [column for column in dataset.columns if column not in EXPECTED_COLUMNS]
    if missing or extra:
        raise ValueError(f"Unexpected H2 schema. Missing={missing}; extra={extra}")
    if len(dataset) != 79_330:
        raise ValueError(f"Expected 79,330 H2 rows, found {len(dataset):,}")
    return dataset
