# features.py

# 1. The Blacklist: Leaks and High-Cardinality ID Noise to drop
LEAKY_AND_NOISE_COLS = [
    'ReservationStatus',
    'ReservationStatusDate',
    'AssignedRoomType',
    'BookingChanges',
    'DaysInWaitingList',
    'Agent',
    'Company'
]

# 2. Continuous Numerical Features to isolate for scaling
CONTINUOUS_FEATURES = [
    'LeadTime',
    'ArrivalDateYear',
    'ArrivalDateWeekNumber',
    'ArrivalDateDayOfMonth',
    'StaysInWeekendNights',
    'StaysInWeekNights',
    'Adults',
    'Children',
    'Babies',
    'PreviousCancellations',
    'PreviousBookingsNotCanceled',
    'ADR',
    'RequiredCarParkingSpaces',
    'TotalOfSpecialRequests'
]

# 3. Target Variable
TARGET_COL = 'IsCanceled'