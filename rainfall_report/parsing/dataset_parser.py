import re
from dataclasses import fields

from rainfall_report.constants.dataset_constants import (
    ANNUAL_COLUMN, COLUMN_METADATA_KEY, LAST_UPDATED_PREFIX, MISSING_VALUE_MARKERS, SOURCE_PREFIX, YEAR_COLUMN,
)
from rainfall_report.models.rainfall_data import (
    DatasetMetadata, MonthlyRainfall, SeasonalRainfall, YearRainfall,
)


class DatasetParser:
    """
    Parses a Met Office climate dataset text into its metadata and rainfall by year.

    Values in the file are right-aligned to their header column, and trailing values of the
    current year can be blank, so the rows are sliced by header column positions, not split.
    """

    def __init__(self, raw_text: str):
        """
        Split dataset text into lines and locate its fixed-width columns.

        :param raw_text: Complete text of the source dataset.
        :returns: None.
        """
        self._lines = raw_text.splitlines()
        self._header_index = self._find_header_index()
        self._columns = self._column_spans(self._lines[self._header_index])

    def parse(self) -> tuple[DatasetMetadata, dict[int, YearRainfall]]:
        """
        Parse dataset metadata and yearly rainfall.

        :returns: Metadata and a dictionary of rainfall records keyed by year.
        """
        metadata = self._parse_metadata()
        years = self._parse_years()
        return metadata, years

    def _find_header_index(self) -> int:
        """
        Locate the dataset header beginning with the year column.

        :returns: The zero-based index of the header line.
        """
        for index, line in enumerate(self._lines):
            if line.split()[:1] == [YEAR_COLUMN]:
                return index
        raise ValueError(f"Header row starting with '{YEAR_COLUMN}' not found")

    def _parse_metadata(self) -> DatasetMetadata:
        """
        Read source, update date and description above the dataset
        header.

        :returns: Metadata extracted from the introductory lines.
        """
        source = None
        last_updated = None
        description = []
        for raw_line in self._lines[:self._header_index]:
            line = raw_line.strip()
            if line.startswith(SOURCE_PREFIX):
                source = line[len(SOURCE_PREFIX):].strip()
            elif line.startswith(LAST_UPDATED_PREFIX):
                last_updated = line[len(LAST_UPDATED_PREFIX):].strip()
            elif line:
                description.append(line)
        return DatasetMetadata(source=source, last_updated=last_updated, description=description)

    def _parse_years(self) -> dict[int, YearRainfall]:
        """
        Parse nonblank data rows into yearly rainfall records.

        :returns: Rainfall records keyed by integer year.
        """
        years = {}
        for line in self._lines[self._header_index + 1:]:
            if line.strip():
                row = self._split_row(line)
                year_text = row[YEAR_COLUMN]
                try:
                    year = int(year_text)
                except ValueError as error:
                    raise ValueError(f"Invalid year: {year_text!r}") from error
                years[year] = self._parse_year(row)
        return years

    def _parse_year(self, row: dict[str, str]) -> YearRainfall:
        """
        Convert one dataset row into monthly, seasonal and annual rainfall.

        :param row: Cell text keyed by dataset column name.
        :returns: The parsed yearly rainfall record.
        """
        months = MonthlyRainfall(**self._values_by_field(row, MonthlyRainfall))
        seasons = SeasonalRainfall(**self._values_by_field(row, SeasonalRainfall))
        annual = self._to_float(row.get(ANNUAL_COLUMN, ""))
        return YearRainfall(months=months, seasons=seasons, annual=annual)

    def _split_row(self, line: str) -> dict[str, str]:
        """
        Extract cells using the fixed-width column boundaries.

        :param line: One fixed-width data line.
        :returns: Trimmed cell text keyed by dataset column name.
        """
        row = {}
        for column_name, (start, end) in self._columns.items():
            row[column_name] = line[start:end].strip()
        return row

    def _values_by_field(
        self,
        row: dict[str, str],
        rainfall_class: type[MonthlyRainfall] | type[SeasonalRainfall],
    ) -> dict[str, float | None]:
        """
        Map dataset cells to dataclass fields using their column
        metadata.

        :param row: Cell text keyed by dataset column name.
        :param rainfall_class: Dataclass type whose field metadata identifies source columns.
        :returns: Numeric values or None keyed by dataclass field name.
        """
        values = {}
        for rainfall_field in fields(rainfall_class):
            column = rainfall_field.metadata[COLUMN_METADATA_KEY]
            values[rainfall_field.name] = self._to_float(row.get(column, ""))
        return values

    @staticmethod
    def _column_spans(header: str) -> dict[str, tuple[int, int]]:
        """
        Determine column boundaries from right-aligned header labels.

        :param header: The dataset column header line.
        :returns: Column names mapped to start-inclusive, end-exclusive character offsets.
        """
        spans = {}
        previous_end = 0
        for match in re.finditer(r"\S+", header):
            spans[match.group()] = (previous_end, match.end())
            previous_end = match.end()
        return spans

    @staticmethod
    def _to_float(value: str) -> float | None:
        """
        Convert a dataset cell to a number or a missing value.

        :param value: Trimmed dataset cell text.
        :returns: None for a missing-value marker, otherwise the parsed
            float.
        """
        if value in MISSING_VALUE_MARKERS:
            return None
        return float(value)
