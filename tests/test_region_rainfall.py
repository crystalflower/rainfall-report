from tests.test_data.model_data import (
    MODEL_ANNUAL_TOTALS, MODEL_FIRST_YEAR, MODEL_FIRST_YEAR_RAINFALL,
    MODEL_INCOMPLETE_YEAR, MODEL_REPORT_YEAR, MODEL_REPORT_YEAR_RAINFALL,
)
from tests.utils.model_builders import build_model, build_year


def test_last_complete_year_skips_year_without_annual_total():
    """
    Given complete totals through 2025 and no annual total for 2026.
    When the latest complete year is requested.
    Then the result is 2025.
    """
    model = build_model({
        MODEL_FIRST_YEAR: build_year(MODEL_FIRST_YEAR_RAINFALL),
        MODEL_REPORT_YEAR: build_year(MODEL_REPORT_YEAR_RAINFALL),
        MODEL_INCOMPLETE_YEAR: build_year(None),
    })

    assert model.last_complete_year == MODEL_REPORT_YEAR


def test_annual_totals_are_sorted_and_skip_incomplete_years():
    """
    Given years in unsorted order, including one without an annual
    total.
    When annual totals are requested.
    Then only complete totals remain, ordered by year.
    """
    model = build_model({
        MODEL_REPORT_YEAR: build_year(MODEL_REPORT_YEAR_RAINFALL),
        MODEL_INCOMPLETE_YEAR: build_year(None),
        MODEL_FIRST_YEAR: build_year(MODEL_FIRST_YEAR_RAINFALL),
    })

    assert model.annual_totals() == MODEL_ANNUAL_TOTALS
