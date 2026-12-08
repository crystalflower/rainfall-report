from rainfall_report import __main__ as app
from rainfall_report.api.met_office_api import ApiError
from tests.test_data.dataset_text import DATASET_TEXT


def test_network_failure_exits_with_message(monkeypatch, capsys):
    """
    Given a rainfall download that raises ApiError.
    When the application runs.
    Then it returns exit code 1 and writes the download error to stderr.
    """

    def fail(self, region):
        raise ApiError("network unavailable")

    monkeypatch.setattr(app.MetOfficeApi, "get_rainfall", fail)

    assert app.main() == 1
    assert (
        "Could not load rainfall data: network unavailable"
        in capsys.readouterr().err
    )


def test_successful_run_builds_report(monkeypatch):
    """
    Given valid dataset text supplied without network access.
    When the application runs with browser opening replaced by report capture.
    Then it returns 0 and produces one HTML report covering 1836–2025.
    """
    monkeypatch.setattr(app.MetOfficeApi, "get_rainfall", lambda self, region: DATASET_TEXT)
    reports: list[str] = []
    monkeypatch.setattr(app.RainfallReport, "open_in_browser", lambda self: reports.append(self.to_html()))

    assert app.main() == 0
    assert len(reports) == 1
    assert "1836–2025" in reports[0]
