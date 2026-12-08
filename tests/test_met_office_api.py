from urllib.error import URLError

import pytest

from rainfall_report.api import met_office_api
from rainfall_report.api.met_office_api import ApiError, MetOfficeApi
from rainfall_report.models.region_rainfall import Region
from tests.test_data.expected_texts import WEST_DATASET_FILE


def test_get_rainfall_wraps_network_error(monkeypatch):
    """
    Given a network request that raises URLError.
    When rainfall for Scotland West is requested.
    Then ApiError includes the affected dataset filename.
    """
    def failing_urlopen(request, timeout):
        raise URLError("no route")

    monkeypatch.setattr(met_office_api, "urlopen", failing_urlopen)

    with pytest.raises(ApiError, match=WEST_DATASET_FILE):
        MetOfficeApi().get_rainfall(Region.SCOTLAND_WEST)
