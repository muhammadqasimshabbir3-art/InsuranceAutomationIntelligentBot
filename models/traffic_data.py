"""Traffic data models."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TrafficData:
    """Model for traffic data entry."""

    country: str
    year: str
    rate: float
    gender: Optional[str] = None

    @classmethod
    def from_dict(
        cls,
        data: dict,
        country_key: str = "SpatialDim",
        year_key: str = "TimeDim",
        rate_key: str = "NumericValue",
        gender_key: str = "Dim1",
    ) -> "TrafficData":
        """
        Create TrafficData from dictionary.

        Args:
            data: Dictionary containing traffic data
            country_key: Key for country in dictionary
            year_key: Key for year in dictionary
            rate_key: Key for rate in dictionary
            gender_key: Key for gender in dictionary

        Returns:
            TrafficData instance
        """
        return cls(
            country=data.get(country_key, ""),
            year=data.get(year_key, ""),
            rate=float(data.get(rate_key, 0.0)),
            gender=data.get(gender_key),
        )


@dataclass
class WorkItemPayload:
    """Model for work item payload."""

    country: str
    year: str
    rate: float

    def to_dict(self) -> dict:
        """
        Convert to dictionary for work item creation.

        Returns:
            Dictionary representation
        """
        return {"country": self.country, "year": self.year, "rate": self.rate}

    @classmethod
    def from_traffic_data(cls, traffic_data: TrafficData) -> "WorkItemPayload":
        """
        Create WorkItemPayload from TrafficData.

        Args:
            traffic_data: TrafficData instance

        Returns:
            WorkItemPayload instance
        """
        return cls(country=traffic_data.country, year=traffic_data.year, rate=traffic_data.rate)
