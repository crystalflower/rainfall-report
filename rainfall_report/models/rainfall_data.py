from dataclasses import dataclass, field, fields
from typing import Any

from rainfall_report.constants.dataset_constants import COLUMN_METADATA_KEY


def column_field(column: str) -> Any:
    """
    Link a model field to the dataset header used by
    DatasetParser._values_by_field().

    :param column: Header label of the source dataset column.
    :returns: A dataclass field carrying the dataset column name in its metadata.
    """
    return field(metadata={COLUMN_METADATA_KEY: column})


@dataclass(frozen=True)
class MonthlyRainfall:
    january: float | None = column_field("jan")
    february: float | None = column_field("feb")
    march: float | None = column_field("mar")
    april: float | None = column_field("apr")
    may: float | None = column_field("may")
    june: float | None = column_field("jun")
    july: float | None = column_field("jul")
    august: float | None = column_field("aug")
    september: float | None = column_field("sep")
    october: float | None = column_field("oct")
    november: float | None = column_field("nov")
    december: float | None = column_field("dec")


@dataclass(frozen=True)
class SeasonalRainfall:
    """
    Rainfall in mm. Winter includes December of the previous year.
    """
    winter: float | None = column_field("win")
    spring: float | None = column_field("spr")
    summer: float | None = column_field("sum")
    autumn: float | None = column_field("aut")


SEASONS = [season.name for season in fields(SeasonalRainfall)]


@dataclass(frozen=True)
class YearRainfall:
    months: MonthlyRainfall
    seasons: SeasonalRainfall
    annual: float | None


@dataclass(frozen=True)
class DatasetMetadata:
    source: str | None
    last_updated: str | None
    description: list[str] = field(default_factory=list)
