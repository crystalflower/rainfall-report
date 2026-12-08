import plotly.graph_objects as go

from rainfall_report.constants.chart_constants import (
    ANNUAL_LINE_OPACITY, ANNUAL_LINE_WIDTH, AVERAGE_LINE_WIDTH, CHART_HEIGHT, CHART_MARGIN, CHART_TEMPLATE,
    FONT_FAMILY, GRID_COLOR, HIGHLIGHT_MARKER_SIZE, MARKER_RING_WIDTH, REGION_COLORS, ROLLING_WINDOW_YEARS,
    SURFACE_COLOR, TEXT_PRIMARY_COLOR, TEXT_SECONDARY_COLOR,
)
from rainfall_report.constants.rainfall_constants import RAINFALL_UNIT, REGION_NAMES
from rainfall_report.models.region_rainfall import RegionRainfall


class RainfallChart:
    def __init__(self, regional_rainfall: list[RegionRainfall]):
        """
        Store the regional rainfall used to build charts.

        :param regional_rainfall: Rainfall records for the regions included in the report.
        :returns: None.
        """
        self._regional_rainfall = regional_rainfall

    def annual_totals_chart(self, year: int, window: int = ROLLING_WINDOW_YEARS) -> go.Figure:
        """
        Build annual rainfall lines, rolling averages and reference-year
        markers.

        :param year: Reference year to display or look up.
        :param window: Number of consecutive years in the averaging window.
        :returns: The configured Plotly figure.
        """
        if window < 1:
            raise ValueError("The averaging window must be positive")
        figure = go.Figure()
        for region_rainfall in self._regional_rainfall:
            self._add_region(figure, region_rainfall, year, window)
        self._apply_layout(figure)
        figure.update_layout(hovermode="x unified")
        return figure

    def _add_region(self, figure: go.Figure, region_rainfall: RegionRainfall, year: int, window: int) -> None:
        """
        Add annual rainfall, averages and an optional year marker to the
        figure.

        :param figure: Plotly figure to update.
        :param region_rainfall: Rainfall records for a single region.
        :param year: Reference year to display or look up.
        :param window: Number of consecutive years in the averaging window.
        :returns: None; the supplied figure is updated in place.
        """
        region_name = REGION_NAMES[region_rainfall.region]
        region_color = REGION_COLORS[region_rainfall.region]
        annual_totals = region_rainfall.annual_totals()
        if not annual_totals:
            return

        # Keep missing calendar years so averages and lines do not bridge gaps in the data.
        years = list(range(min(annual_totals), max(annual_totals) + 1))
        rainfall_values = [annual_totals.get(record_year) for record_year in years]
        average_values = self._get_average_values_for_window(rainfall_values, window)

        figure.add_scatter(
            x=years, y=rainfall_values,
            name=f"{region_name}, annual",
            legendgroup=region_name, mode="lines",
            line={"color": region_color, "width": ANNUAL_LINE_WIDTH},
            opacity=ANNUAL_LINE_OPACITY, connectgaps=False,
            hovertemplate=(
                f"{region_name}: %{{y:.0f}} {RAINFALL_UNIT}<extra></extra>"
            ),
        )
        figure.add_scatter(
            x=years, y=average_values,
            name=f"{region_name}, {window}-year average",
            legendgroup=region_name, mode="lines",
            line={
                "color": region_color,
                "width": AVERAGE_LINE_WIDTH,
                "shape": "spline",
            },
            connectgaps=False,
            hovertemplate=(
                f"{region_name}, {window}-year average: %{{y:.0f}} {RAINFALL_UNIT}<extra></extra>"
            ),
        )
        if year in annual_totals:
            figure.add_scatter(
                x=[year], y=[annual_totals[year]],
                mode="markers+text", showlegend=False, hoverinfo="skip",
                marker={
                    "color": region_color, "size": HIGHLIGHT_MARKER_SIZE,
                    "line": {"color": SURFACE_COLOR, "width": MARKER_RING_WIDTH},
                },
                text=[f"{year}: {annual_totals[year]:.0f} {RAINFALL_UNIT}"],
                textposition="bottom center",
                textfont={"color": TEXT_PRIMARY_COLOR},
            )

    @staticmethod
    def _get_average_values_for_window(values: list[float | None], window: int) -> list[float | None]:
        """
        Calculate averages only for complete windows of consecutive
        yearly values.

        :param values: Annual values in calendar order, including None for missing years.
        :param window: Number of consecutive years in the averaging window.
        :returns: One average per input value, or None where the window is incomplete.
        """
        if window < 1:
            raise ValueError("The averaging window must be positive")
        average_values = []
        for end in range(1, len(values) + 1):
            rainfall_in_window = values[max(0, end - window):end]
            known_values = [value for value in rainfall_in_window if value is not None]
            # An average needs a value for every calendar year in the window.
            if len(known_values) < window:
                average_values.append(None)
                continue
            average_values.append(sum(known_values) / window)
        return average_values

    @staticmethod
    def _apply_layout(figure: go.Figure) -> None:
        """
        Apply the shared chart layout and axis styling.

        :param figure: Plotly figure to update.
        :returns: None; the supplied figure is updated in place.
        """
        figure.update_layout(
            template=CHART_TEMPLATE,
            height=CHART_HEIGHT,
            font={"family": FONT_FAMILY, "color": TEXT_SECONDARY_COLOR},
            paper_bgcolor=SURFACE_COLOR,
            plot_bgcolor=SURFACE_COLOR,
            legend={
                "orientation": "h",
                "x": 0,
                "y": 1.02,
                "yanchor": "bottom",
                "font": {"color": TEXT_PRIMARY_COLOR},
            },
            margin=CHART_MARGIN,
            yaxis={
                "title": f"Rainfall, {RAINFALL_UNIT}",
                "gridcolor": GRID_COLOR, "gridwidth": 1, "zeroline": False,
                "rangemode": "tozero",
            },
            xaxis={"showgrid": False, "linecolor": GRID_COLOR},
        )
