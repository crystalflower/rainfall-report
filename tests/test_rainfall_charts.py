import plotly.graph_objects as go
import pytest

from rainfall_report.charts.rainfall_chart import RainfallChart
from tests.test_data.expected_texts import (
    ANNUAL_LINE_NAME,
    MARKED_YEAR_LABEL,
    TWO_YEAR_AVERAGE_LINE_NAME,
)
from tests.test_data.model_data import (
    EXPECTED_AVERAGE_AFTER_GAP,
    EXPECTED_TWO_YEAR_AVERAGE,
    GAP_AVERAGE_WINDOW,
    GAP_SERIES_FIRST_YEAR,
    GAP_SERIES_LAST_YEAR,
    MISSING_YEAR,
    MODEL_ANNUAL_TOTALS,
    MODEL_FIRST_YEAR_RAINFALL,
    MODEL_INCOMPLETE_YEAR,
    MODEL_REPORT_YEAR,
    MODEL_REPORT_YEAR_RAINFALL,
    THREE_YEAR_WINDOW,
    TWO_YEAR_WINDOW,
)
from tests.utils.model_builders import (
    build_model,
    build_model_from_annual,
    build_year,
)


def test_rolling_average_starts_when_three_year_window_is_full():
    """
    Given five annual rainfall totals and a three-year window.
    When rolling averages are calculated.
    Then the first two values are None, followed by averages of each full window.
    """
    annual_rainfall = [900, 1200, 1500, 1800, 2100]
    window_years = THREE_YEAR_WINDOW
    expected_averages = [None, None, 1200, 1500, 1800]

    averages = RainfallChart._get_average_values_for_window(annual_rainfall, window_years)

    assert averages == expected_averages


def test_rolling_average_is_missing_when_series_is_shorter_than_window():
    """
    Given only two annual totals for a three-year window.
    When rolling averages are calculated.
    Then both results are None because no full window exists.
    """
    annual_rainfall = [900, 1200]
    window_years = THREE_YEAR_WINDOW
    expected_averages = [None, None]

    averages = RainfallChart._get_average_values_for_window(annual_rainfall, window_years)

    assert averages == expected_averages


def test_annual_totals_draws_annual_line():
    """
    Given annual totals of 1000 and 1100 mm for Scotland West.
    When the chart is built.
    Then its annual Scatter trace has the region label and the original totals.
    """
    model = build_model_from_annual(MODEL_ANNUAL_TOTALS)

    figure = RainfallChart([model]).annual_totals_chart(MODEL_REPORT_YEAR, window=TWO_YEAR_WINDOW)

    annual = figure.data[0]
    assert isinstance(annual, go.Scatter)
    assert annual.name == ANNUAL_LINE_NAME
    assert list(annual.y) == [MODEL_FIRST_YEAR_RAINFALL, MODEL_REPORT_YEAR_RAINFALL]


def test_annual_totals_draws_average_line():
    """
    Given totals of 1000 and 1100 mm and a two-year window.
    When the chart is built.
    Then its average Scatter trace has the expected label and values None and 1050.
    """
    model = build_model_from_annual(MODEL_ANNUAL_TOTALS)

    figure = RainfallChart([model]).annual_totals_chart(MODEL_REPORT_YEAR, window=TWO_YEAR_WINDOW)

    average = figure.data[1]
    assert isinstance(average, go.Scatter)
    assert average.name == TWO_YEAR_AVERAGE_LINE_NAME
    assert list(average.y) == [None, EXPECTED_TWO_YEAR_AVERAGE]


def test_annual_totals_marks_selected_year():
    """
    Given a total of 1100 mm for the selected year 2025.
    When the chart is built.
    Then a Scatter marker identifies 2025 with its rainfall label.
    """
    model = build_model_from_annual(MODEL_ANNUAL_TOTALS)

    figure = RainfallChart([model]).annual_totals_chart(MODEL_REPORT_YEAR, window=TWO_YEAR_WINDOW)

    marker = figure.data[2]
    assert isinstance(marker, go.Scatter)
    assert list(marker.x) == [MODEL_REPORT_YEAR]
    assert list(marker.text) == [MARKED_YEAR_LABEL]


def test_annual_totals_marks_nothing_for_year_without_total():
    """
    Given annual totals ending in 2025 and a selected year of 2026.
    When the chart is built.
    Then only the annual and average traces exist, with no year marker.
    """
    model = build_model_from_annual(MODEL_ANNUAL_TOTALS)

    figure = RainfallChart([model]).annual_totals_chart(MODEL_INCOMPLETE_YEAR, window=TWO_YEAR_WINDOW)

    assert [trace.name for trace in figure.data] == [ANNUAL_LINE_NAME, TWO_YEAR_AVERAGE_LINE_NAME]


@pytest.mark.parametrize("missing_year", [False, True])
def test_average_requires_consecutive_years_and_recovers_after_gap(missing_year):
    """
    Given data for 2000–2013 with 2003 absent or missing its annual total.
    When a chart with a ten-year average is built.
    Then 2003 stays empty and the average resumes at 8.5 only in 2013, without connecting gaps.
    """
    calendar_years = list(range(GAP_SERIES_FIRST_YEAR, GAP_SERIES_LAST_YEAR + 1))
    missing_year_index = MISSING_YEAR - GAP_SERIES_FIRST_YEAR
    years = {year: build_year(float(year - GAP_SERIES_FIRST_YEAR)) for year in calendar_years}
    if missing_year:
        del years[MISSING_YEAR]
    else:
        years[MISSING_YEAR] = build_year(None)
    figure = RainfallChart([build_model(years)]).annual_totals_chart(GAP_SERIES_LAST_YEAR, window=GAP_AVERAGE_WINDOW,)
    expected_averages: list[float | None] = [None] * (len(calendar_years) - 1)
    expected_averages.append(EXPECTED_AVERAGE_AFTER_GAP)

    annual, average, _ = figure.data
    assert isinstance(annual, go.Scatter)
    assert isinstance(average, go.Scatter)
    assert list(annual.x) == calendar_years
    assert annual.y[missing_year_index] is None
    assert list(average.y) == expected_averages
    assert average.connectgaps is False


@pytest.mark.parametrize("window", [0, -1])
def test_average_rejects_nonpositive_window(window):
    """
    Given an averaging window of zero or minus one.
    When chart construction is requested.
    Then ValueError states that the window must be positive.
    """
    with pytest.raises(ValueError, match="positive"):
        RainfallChart([]).annual_totals_chart(MODEL_REPORT_YEAR, window=window)
