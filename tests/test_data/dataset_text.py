DATASET_TEXT = "\n".join([
    "Areal values from HadUK-Grid 1km gridded climate data from land surface network",
    "Source: Met Office National Climate Information Centre",
    "Monthly, seasonal and annual total precipitation amount for Scotland W",
    "Areal series, starting in 1836",
    "Last updated 01-Dec-2026 12:20",
    "year    jan    feb    mar    apr    may    jun    jul    aug    sep    "
    "oct    nov    dec     win     spr     sum     aut     ann",
    "1836  207.3   94.3  158.7   99.4    7.1  114.2  212.0  122.8  179.6  130.4  "
    "179.9  186.8     ---   265.2   449.0   489.9  1692.5",
    "1837  101.2  151.3   51.9   64.5   59.1   76.2  111.5  105.4   82.1  172.3  "
    "168.6  158.0   439.3   175.5   293.1   422.9  1302.0",
    "",
    "2025   99.4  129.2   79.6   55.1  105.6  145.1  117.6  129.5  177.5  208.7  "
    "230.3  233.0   469.9   240.3   392.2   616.4  1710.5",
    "2026  163.7  132.9  163.2  120.3   76.0  148.0   82.5  105.9  198.1  209.1  "
    "136.3          529.5   359.5   336.4   543.5        ",
    "",
])

DATASET_WITHOUT_HEADER_TEXT = "\n".join([
    "Source: Met Office National Climate Information Centre",
    "1836  207.3   94.3  158.7",
])

DESCRIPTION_LINES = [
    "Areal values from HadUK-Grid 1km gridded climate data from land surface network",
    "Monthly, seasonal and annual total precipitation amount for Scotland W",
    "Areal series, starting in 1836",
]
SOURCE = "Met Office National Climate Information Centre"
LAST_UPDATED = "01-Dec-2026 12:20"

DATASET_YEARS = [1836, 1837, 2025, 2026]

FIRST_YEAR = 1836
LAST_YEAR = 2026
FIRST_YEAR_MONTHS = [207.3, 94.3, 158.7, 99.4, 7.1, 114.2, 212.0, 122.8, 179.6, 130.4, 179.9, 186.8]
FIRST_YEAR_SEASONS = {"winter": None, "spring": 265.2, "summer": 449.0, "autumn": 489.9}
FIRST_YEAR_ANNUAL = 1692.5

PARTIAL_YEAR_MONTHS = [163.7, 132.9, 163.2, 120.3, 76.0, 148.0, 82.5, 105.9, 198.1, 209.1, 136.3, None]
PARTIAL_YEAR_SEASONS = {"winter": 529.5, "spring": 359.5, "summer": 336.4, "autumn": 543.5}
