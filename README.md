# Scotland rainfall report

Downloads the Met Office monthly rainfall series for Scotland West and Scotland East and opens an HTML report
in the browser with a chart of annual rainfall since 1836 and a 10-year average.

Data: [Met Office UK climate datasets](https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series),
regional areal series.

## Original task

Download Met Office rainfall data for Scotland West and Scotland East, compare annual rainfall
on a chart, and open the results as an HTML report.

## Setup

Python 3.10 or newer.

```
python -m venv venv
venv\Scripts\activate            # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

## Run

From the project root:

```
python -m rainfall_report
```

The report opens in your default browser from a temporary file; nothing is written to the project.
In PyCharm, create a Python run configuration with **Module name** `rainfall_report` instead of a script path.

A year is considered complete when the dataset contains an annual total. The report uses the earlier
of the two regions' latest complete years as its reference year, without a hard-coded date.

The rolling average requires consecutive calendar years with complete annual totals. Missing years leave
gaps in both the annual line and any averaging window containing them.

Download and data-format failures print a short error to stderr and exit with code 1.

## Tests

```
python -m pytest
```

No test touches the network.

## How it works

```
rainfall_report/
  __main__.py     the pipeline: download → parse → chart → report
  api/            downloads the dataset text from the Met Office
  parsing/        turns the fixed-width text into models
  models/         dataclasses: RegionRainfall, YearRainfall, Region, ...
  charts/         the Plotly chart
  report/         fills the HTML template and opens it
  constants/      settings, grouped by the part that uses them
tests/
  test_*.py       one test module per part
  test_data/      sample dataset, fill data and expected texts
  utils/          builders for models and reports
```
