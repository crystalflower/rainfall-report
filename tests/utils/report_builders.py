import plotly.graph_objects as go

from rainfall_report.report.rainfall_report import RainfallReport
from tests.test_data.model_data import MODEL_ANNUAL_TOTALS, MODEL_REPORT_YEAR
from tests.utils.model_builders import build_model_from_annual


def build_report() -> RainfallReport:
    model = build_model_from_annual(MODEL_ANNUAL_TOTALS)
    return RainfallReport([model], MODEL_REPORT_YEAR, go.Figure())
