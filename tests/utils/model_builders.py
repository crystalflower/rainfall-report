from rainfall_report.models.rainfall_data import (
    SEASONS, DatasetMetadata, MonthlyRainfall, SeasonalRainfall, YearRainfall,
)
from rainfall_report.models.region_rainfall import Region, RegionRainfall
from tests.test_data.model_data import MODEL_LAST_UPDATED, MODEL_SOURCE


def build_year(
    annual: float | None,
    months: list[float | None] | None = None,
    seasons: dict[str, float | None] | None = None,
) -> YearRainfall:
    if months is None:
        months = [None if annual is None else annual / 12] * 12
    if seasons is None:
        seasons = {season: None if annual is None else annual / 4 for season in SEASONS}
    return YearRainfall(months=MonthlyRainfall(*months), seasons=SeasonalRainfall(**seasons), annual=annual)


def build_model(years: dict[int, YearRainfall], region: Region = Region.SCOTLAND_WEST) -> RegionRainfall:
    metadata = DatasetMetadata(source=MODEL_SOURCE, last_updated=MODEL_LAST_UPDATED)
    return RegionRainfall(region=region, metadata=metadata, years=years)


def build_model_from_annual(annual_by_year: dict[int, float], region: Region = Region.SCOTLAND_WEST) -> RegionRainfall:
    return build_model({year: build_year(annual) for year, annual in annual_by_year.items()}, region)
