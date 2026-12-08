from urllib.error import URLError
from urllib.request import Request, urlopen

from rainfall_report.constants.api_constants import (
    BASE_URL, REQUEST_TIMEOUT_SECONDS, USER_AGENT,
)
from rainfall_report.constants.base_constants import ENCODING
from rainfall_report.models.region_rainfall import Region


class ApiError(Exception):
    pass


class MetOfficeApi:
    def __init__(self, base_url: str = BASE_URL,
                 timeout: int = REQUEST_TIMEOUT_SECONDS):
        """
        Configure the dataset endpoint and request timeout.

        :param base_url: Base address of the Met Office dataset
            collection.
        :param timeout: Request timeout in seconds.
        :returns: None.
        """
        self.base_url = base_url
        self.timeout = timeout

    def get_rainfall(self, region: Region) -> str:
        """
        Download the rainfall dataset for a region.

        :param region: Region whose rainfall is requested.
        :returns: Decoded dataset text.
        """
        dataset_url = f"{self.base_url}/Rainfall/date/{region.value}.txt"
        return self._fetch_text(dataset_url)

    def _fetch_text(self, url: str) -> str:
        """
        Fetch dataset text using the response charset or the default
        encoding.

        :param url: Dataset URL to fetch.
        :returns: Decoded response body.
        """
        request = Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                charset = response.headers.get_content_charset() or ENCODING
                return response.read().decode(charset)
        except (URLError, OSError) as error:
            raise ApiError(f"Failed to fetch {url}: {error}") from error
