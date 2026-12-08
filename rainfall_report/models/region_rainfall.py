from dataclasses import dataclass
from enum import Enum

from rainfall_report.models.rainfall_data import DatasetMetadata, YearRainfall


class Region(str, Enum):
    SCOTLAND_WEST = "Scotland_W"
    SCOTLAND_EAST = "Scotland_E"


@dataclass(frozen=True)
class RegionRainfall:
    region: Region
    metadata: DatasetMetadata
    years: dict[int, YearRainfall]

    def __getitem__(self, year: int) -> YearRainfall:
        """
        Look up rainfall data for a recorded year.

        :param year: Reference year to display or look up.
        :returns: Monthly, seasonal and annual rainfall for the requested year.
        """
        return self.years[year]

    @property
    def first_year(self) -> int:
        """
        Find the earliest year in the regional dataset.

        :returns: The smallest recorded year.
        """
        return min(self.years)

    @property
    def last_complete_year(self) -> int:
        """
        Find the latest year with a published annual total.

        :returns: The latest year whose annual total is not None.
        """
        complete_years = [
            year for year, data in self.years.items()
            if data.annual is not None
        ]
        return max(complete_years)

    def annual_totals(self) -> dict[int, float]:
        """
        Collect published annual totals in chronological order.

        :returns: Annual rainfall keyed by year, excluding missing totals.
        """
        totals = {}
        for year, data in sorted(self.years.items()):
            if data.annual is not None:
                totals[year] = data.annual
        return totals
