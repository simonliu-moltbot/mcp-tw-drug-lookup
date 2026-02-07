# Taiwan FDA Drug Open Data
# Dataset: https://data.gov.tw/dataset/3494
# API: https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=36&type=json
# This dataset is huge (Western Medicine License).
# We might need to implement a streaming parser or download a subset.
# Actually, the FDA has a query API?
# https://data.fda.gov.tw/frontsite/data/DataAction.do?method=doList&infoId=36
# The "method=doList" might return paginated results?
# Let's try `https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=36&type=json` - this is the full dump.

# Alternative: Use "PIL-01" (Drug Appearance) - smaller?
# Or "38" (Ingredients)?

# Let's try to query via a hidden API or just download the first few MB?
# No, we need a reliable search.
# If no search API exists, we must download the full JSON once and cache it (sqlite).
# It's safer for "Production Grade".

import os

DB_PATH = os.path.join(os.path.dirname(__file__), "drugs.db")
JSON_URL = "https://data.fda.gov.tw/opendata/exportDataList.do?method=ExportData&InfoId=36&type=json"
