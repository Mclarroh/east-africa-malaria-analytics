"""Public-source malaria incidence ingestion and validation.

WHO indicator: estimated new malaria cases per 1,000 population at risk, annually.
Primary distribution: Our World in Data (WHO GHO via World Bank).
Fallback distribution: World Bank indicator SH.MLR.INCD.P3 (also sourced from WHO).
No individual-level or confidential data are used.
"""

from io import BytesIO
import pandas as pd
import requests

OWID_URL = "https://ourworldindata.org/grapher/incidence-of-malaria.csv"
WB_URL = (
    "https://api.worldbank.org/v2/country/KEN;UGA;TZA;RWA;BDI;ETH;SSD;SOM/"
    "indicator/SH.MLR.INCD.P3?format=json&per_page=2000"
)
COUNTRIES = {
    "KEN": "Kenya",
    "UGA": "Uganda",
    "TZA": "Tanzania",
    "RWA": "Rwanda",
    "BDI": "Burundi",
    "ETH": "Ethiopia",
    "SSD": "South Sudan",
    "SOM": "Somalia",
}
COLUMNS = ["country", "iso3", "year", "incidence_per_1000"]
HEADERS = {"User-Agent": "EastAfricaMalariaAnalytics/1.0 (academic portfolio; public data)"}


def standardize_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate a normalized annual country-indicator table.

    Rows with missing / invalid values are omitted; duplicates are rejected rather
    than silently aggregated, because incidence rates must not be summed.
    """
    missing = set(COLUMNS).difference(raw.columns)
    if missing:
        raise ValueError(f"Data are missing required fields: {sorted(missing)}")
    data = raw[COLUMNS].copy()
    data["iso3"] = data["iso3"].astype("string").str.strip().str.upper()
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["incidence_per_1000"] = pd.to_numeric(data["incidence_per_1000"], errors="coerce")
    data = data.loc[data["iso3"].isin(COUNTRIES)].copy()
    data = data.dropna(subset=["iso3", "year", "incidence_per_1000"])
    data = data.loc[(data["year"] >= 2000) & (data["year"] <= 2100)]
    data = data.loc[data["incidence_per_1000"] >= 0].copy()
    data["year"] = data["year"].astype(int)
    data["country"] = data["iso3"].map(COUNTRIES)
    if data.duplicated(subset=["iso3", "year"]).any():
        raise ValueError("Duplicate country-year values found: source needs manual review.")
    if data.empty:
        raise ValueError("No valid malaria incidence observations found for the selected countries.")
    return data.sort_values(["country", "year"]).reset_index(drop=True)


def from_owid_csv(payload: bytes) -> pd.DataFrame:
    raw = pd.read_csv(BytesIO(payload), low_memory=False)
    essential = {"Entity", "Code", "Year"}
    if not essential.issubset(set(raw.columns)):
        raise ValueError("Unexpected Our World in Data CSV column structure.")
    measures = [c for c in raw.columns if c not in essential]
    if len(measures) != 1:
        raise ValueError(f"Expected exactly one incidence measure; found {len(measures)}")
    return standardize_data(pd.DataFrame({
        "country": raw["Entity"],
        "iso3": raw["Code"],
        "year": raw["Year"],
        "incidence_per_1000": raw[measures[0]],
    }))


def from_world_bank_json(payload: object) -> pd.DataFrame:
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise ValueError("Unexpected World Bank API response.")
    rows = []
    for item in payload[1]:
        rows.append({
            "country": item.get("country", {}).get("value", ""),
            "iso3": item.get("countryiso3code"),
            "year": item.get("date"),
            "incidence_per_1000": item.get("value"),
        })
    return standardize_data(pd.DataFrame(rows, columns=COLUMNS))


def load_live_data() -> tuple[pd.DataFrame, str]:
    """Retrieve live public data, trying the primary source then a WHO-derived fallback."""
    failures = []
    try:
        response = requests.get(OWID_URL, headers=HEADERS, timeout=35)
        response.raise_for_status()
        return from_owid_csv(response.content), "WHO GHO via World Bank / Our World in Data"
    except (requests.RequestException, ValueError, pd.errors.ParserError) as exc:
        failures.append(f"OWID: {type(exc).__name__}: {str(exc)[:170]}")
    try:
        response = requests.get(WB_URL, headers=HEADERS, timeout=35)
        response.raise_for_status()
        return from_world_bank_json(response.json()), "WHO GHO via World Bank API"
    except (requests.RequestException, ValueError, TypeError) as exc:
        failures.append(f"World Bank: {type(exc).__name__}: {str(exc)[:170]}")
    raise RuntimeError("Could not retrieve live public data. " + " | ".join(failures))
