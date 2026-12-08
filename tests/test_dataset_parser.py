from dataclasses import astuple, asdict

import pytest

from rainfall_report.models.rainfall_data import DatasetMetadata
from rainfall_report.parsing.dataset_parser import DatasetParser
from tests.test_data.dataset_text import (
    DATASET_TEXT, DATASET_WITHOUT_HEADER_TEXT, DATASET_YEARS, DESCRIPTION_LINES, FIRST_YEAR_ANNUAL, FIRST_YEAR_MONTHS,
    FIRST_YEAR_SEASONS, LAST_UPDATED, PARTIAL_YEAR_MONTHS, PARTIAL_YEAR_SEASONS, SOURCE, FIRST_YEAR, LAST_YEAR,
)
from tests.test_data.expected_texts import HEADER_NOT_FOUND_ERROR


def test_parse_reads_metadata_above_header():
    """
    Given a dataset with source, update date and description above the
    header.
    When the dataset is parsed.
    Then all metadata matches the values in the file.
    """
    metadata, _ = DatasetParser(DATASET_TEXT).parse()

    assert metadata == DatasetMetadata(source=SOURCE, last_updated=LAST_UPDATED, description=DESCRIPTION_LINES)


def test_parse_returns_every_data_row_by_integer_year():
    """
    Given a dataset containing several years and blank lines.
    When the data rows are parsed.
    Then every year is present as an integer key in file order.
    """
    _, years = DatasetParser(DATASET_TEXT).parse()

    assert list(years) == DATASET_YEARS


def test_parse_reads_complete_row():
    """
    Given a historical row with monthly, seasonal and annual rainfall.
    When the row is parsed.
    Then values match their columns and the missing winter marker
    becomes None.
    """
    _, years = DatasetParser(DATASET_TEXT).parse()

    assert list(astuple(years[FIRST_YEAR].months)) == FIRST_YEAR_MONTHS
    assert asdict(years[FIRST_YEAR].seasons) == FIRST_YEAR_SEASONS
    assert years[FIRST_YEAR].annual == FIRST_YEAR_ANNUAL


def test_parse_reads_blank_values_of_current_year_as_none():
    """
    Given an unfinished year with blank cells.
    When the dataset is parsed.
    Then published values keep their positions and missing values become
    None.
    """
    _, years = DatasetParser(DATASET_TEXT).parse()

    assert list(astuple(years[LAST_YEAR].months)) == PARTIAL_YEAR_MONTHS
    assert asdict(years[LAST_YEAR].seasons) == PARTIAL_YEAR_SEASONS
    assert years[LAST_YEAR].annual is None


def test_parser_without_header_row_raises_value_error():
    """
    Given text without the required year header.
    When the parser is initialized.
    Then ValueError identifies the missing header row.
    """
    with pytest.raises(ValueError, match=HEADER_NOT_FOUND_ERROR):
        DatasetParser(DATASET_WITHOUT_HEADER_TEXT)
