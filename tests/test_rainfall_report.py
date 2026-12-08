import webbrowser

from rainfall_report.constants.base_constants import ENCODING
from tests.test_data.expected_texts import REPORT_SOURCE_HTML, REPORT_SUBTITLE_HTML, REPORT_TITLE_HTML
from tests.utils.report_builders import build_report


def test_to_html_fills_title_subtitle_and_source():
    """
    Given a report with region data and source metadata.
    When HTML is generated.
    Then the title, subtitle and source contain the expected text.
    """
    html = build_report().to_html()

    assert REPORT_TITLE_HTML in html
    assert REPORT_SUBTITLE_HTML in html
    assert REPORT_SOURCE_HTML in html


def test_open_in_browser_opens_written_report(monkeypatch):
    """
    Given a report and a captured browser-open call.
    When the report is opened.
    Then the browser receives the written file URI and the file contains the report title.
    """
    opened: list[str] = []
    monkeypatch.setattr(webbrowser, "open", opened.append)

    path = build_report().open_in_browser()

    try:
        assert opened == [path.as_uri()]
        assert REPORT_TITLE_HTML in path.read_text(encoding=ENCODING)
    finally:
        path.unlink()
