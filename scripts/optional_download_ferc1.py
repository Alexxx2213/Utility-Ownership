"""Optional. Download the original FERC Form 1 databases, 1994-2020, from the PUDL archive.

They are too large for this repository and no other step needs them: the page 102 text is already in
data/raw/ferc1/page102_text_1994_2025.csv. In each zip, page 102 is the table with the field CO_CNTRL_I.
The 2021-2025 reports are in https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/ferc1_xbrl.duckdb,
table control_over_respondent_102_duration.

Example: python scripts/optional_download_ferc1.py 2006 2007
"""
import sys
import urllib.request
from common import BUILD

URL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/zenodo/ferc1/10.5281-zenodo.22172378/ferc1-{}.zip"
folder = BUILD / "ferc1_original"
folder.mkdir(exist_ok=True)
for year in map(int, sys.argv[1:]):
    if not 1994 <= year <= 2020:
        sys.exit("Years 1994 to 2020 only")
    urllib.request.urlretrieve(URL.format(year), folder / f"ferc1-{year}.zip")
    print("saved", folder / f"ferc1-{year}.zip")
