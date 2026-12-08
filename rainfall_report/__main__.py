import sys

from rainfall_report.api.met_office_api import ApiError, MetOfficeApi
from rainfall_report.charts.rainfall_chart import RainfallChart
from rainfall_report.models.region_rainfall import Region
from rainfall_report.models.region_rainfall import RegionRainfall
from rainfall_report.parsing.dataset_parser import DatasetParser
from rainfall_report.report.rainfall_report import RainfallReport


def load_region_rainfall(api: MetOfficeApi, region: Region) -> RegionRainfall:
    """
    Download and parse rainfall data for one region.

    :param api: Client used to download the dataset.
    :param region: Region whose rainfall is requested.
    :returns: Regional metadata and yearly rainfall with at least one complete year.
    """
    raw_region_rainfall_data = api.get_rainfall(region)
    try:
        metadata, years = DatasetParser(raw_region_rainfall_data).parse()
        has_complete_years = any(data.annual is not None for data in years.values())
        if not has_complete_years:
            raise ValueError("No complete years found")
    except ValueError as error:
        raise ValueError(f"Invalid rainfall data for {region.value}: {error}") from error
    return RegionRainfall(region=region, metadata=metadata, years=years)


def main() -> int:
    """
    Build and open the rainfall report, reporting expected failures to stderr.

    :returns: Exit code 0 on success or 1 on a handled failure.
    """
    met_office_api = MetOfficeApi()
    try:
        regional_rainfall = [
            load_region_rainfall(met_office_api, Region.SCOTLAND_WEST),
            load_region_rainfall(met_office_api, Region.SCOTLAND_EAST),
        ]
    except (ApiError, ValueError) as error:
        print(f"Could not load rainfall data: {error}", file=sys.stderr)
        return 1
    # Use the earlier of the two latest years with a published annual total.
    report_year = min(region_rainfall.last_complete_year for region_rainfall in regional_rainfall)

    chart = RainfallChart(regional_rainfall).annual_totals_chart(report_year)
    try:
        RainfallReport(regional_rainfall, report_year, chart).open_in_browser()
    except OSError as error:
        print(f"Could not write the rainfall report: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
