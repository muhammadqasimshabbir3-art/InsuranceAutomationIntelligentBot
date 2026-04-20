"""Constants for traffic data processing."""


class TrafficConstants:
    """Constants for traffic data processing."""

    # Data source URL
    TRAFFIC_DATA_URL = "https://github.com/robocorp/inhuman-insurance-inc/raw/main/RS_198.json"

    # JSON field keys
    COUNTRY_KEY = "SpatialDim"
    YEAR_KEY = "TimeDim"
    RATE_KEY = "NumericValue"
    GENDER_KEY = "Dim1"

    # Filtering constants
    MAX_RATE = 5.0
    BOTH_GENDERS = "BTSX"

    # Sorting
    SORT_DESCENDING = False
