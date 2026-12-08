import tempfile
import webbrowser
from html import escape
from pathlib import Path
from string import Template

import plotly.graph_objects as go

from rainfall_report.constants.base_constants import ENCODING
from rainfall_report.constants.chart_constants import (
    FONT_FAMILY, SURFACE_COLOR, TEXT_PRIMARY_COLOR, TEXT_SECONDARY_COLOR,
)
from rainfall_report.constants.rainfall_constants import COUNTRY_NAME, REGION_NAMES
from rainfall_report.constants.report_constants import REPORT_TEMPLATE_PATH
from rainfall_report.models.region_rainfall import RegionRainfall


class RainfallReport:
    def __init__(self, regional_rainfall: list[RegionRainfall], year: int, chart: go.Figure):
        """
        Store the regional rainfall, reference year and report chart.

        :param regional_rainfall: Rainfall records for the regions included in the report.
        :param year: Reference year to display or look up.
        :param chart: Figure to embed in the HTML report.
        :returns: None.
        """
        self._regional_rainfall = regional_rainfall
        self._year = year
        self._chart = chart

    def to_html(self) -> str:
        """
        Render the report template with escaped text and an embedded chart.

        :returns: The complete HTML document.
        """
        first_year = min(region_rainfall.first_year for region_rainfall in self._regional_rainfall)
        regions = " and ".join(REGION_NAMES[region_rainfall.region] for region_rainfall in self._regional_rainfall)
        metadata = self._regional_rainfall[0].metadata
        title = escape(f"Annual rainfall in {COUNTRY_NAME}, {first_year}–{self._year}")
        subtitle = escape(f"{regions}, {self._year}")
        source = escape(f"Source: {metadata.source}, last updated {metadata.last_updated}")
        chart_html = self._chart.to_html(full_html=False, include_plotlyjs=True, config={"displaylogo": False})

        template_text = REPORT_TEMPLATE_PATH.read_text(encoding=ENCODING)
        template = Template(template_text)
        return template.substitute(
            title=title,
            subtitle=subtitle,
            chart=chart_html,
            source=source,
            surface_color=SURFACE_COLOR,
            text_primary_color=TEXT_PRIMARY_COLOR,
            text_secondary_color=TEXT_SECONDARY_COLOR,
            font_family=FONT_FAMILY,
        )

    def open_in_browser(self) -> Path:
        """
        Write a temporary HTML report and request that the browser open it.

        :returns: The path of the report file, which remains available after the call.
        """
        with tempfile.NamedTemporaryFile("w", encoding=ENCODING, suffix=".html", delete=False) as report_file:
            report_file.write(self.to_html())
        path = Path(report_file.name)
        webbrowser.open(path.as_uri())
        return path
