"""
NSE Market Universe

Provides:
- NSE-listed equity universe
- NSE index universe
- Search functionality
- Yahoo Finance ticker conversion
"""

import pandas as pd
import requests
from io import StringIO
from pathlib import Path
from typing import Optional


# ============================================================
# CONFIGURATION
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
UNIVERSE_DIR = DATA_DIR / "universe"

UNIVERSE_DIR.mkdir(parents=True, exist_ok=True)


NSE_EQUITY_URL = (
    "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
)

NSE_INDEX_URL = (
    "https://www.nseindia.com/api/allIndices"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,"
              "image/avif,image/webp,*/*;q=0.8",
}


# ============================================================
# NSE EQUITIES
# ============================================================

def download_nse_equity_universe() -> pd.DataFrame:
    """
    Download the current NSE equity security list.

    Returns
    -------
    pandas.DataFrame
        Columns:
        SYMBOL
        NAME OF COMPANY
        SERIES
        ISIN NUMBER
    """

    try:
        response = requests.get(
            NSE_EQUITY_URL,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        df = pd.read_csv(StringIO(response.text))

        df.columns = [str(col).strip() for col in df.columns]

        # Keep normal equity series where possible
        if "SERIES" in df.columns:
            df = df[df["SERIES"].astype(str).str.upper() == "EQ"]

        # Clean symbols
        if "SYMBOL" in df.columns:
            df["SYMBOL"] = (
                df["SYMBOL"]
                .astype(str)
                .str.strip()
                .str.upper()
            )

        # Clean company names
        if "NAME OF COMPANY" in df.columns:
            df["NAME OF COMPANY"] = (
                df["NAME OF COMPANY"]
                .astype(str)
                .str.strip()
            )

        # Remove duplicate symbols
        if "SYMBOL" in df.columns:
            df = df.drop_duplicates(subset=["SYMBOL"])

        return df.reset_index(drop=True)

    except Exception as e:
        print(f"Error downloading NSE equity universe: {e}")

        return pd.DataFrame()


def get_nse_equities(
    refresh: bool = False
) -> pd.DataFrame:
    """
    Get NSE equity universe.

    Uses a cached CSV if available.
    """

    cache_file = UNIVERSE_DIR / "nse_equities.csv"

    if cache_file.exists() and not refresh:
        try:
            return pd.read_csv(cache_file)
        except Exception:
            pass

    df = download_nse_equity_universe()

    if not df.empty:
        df.to_csv(cache_file, index=False)

    return df


# ============================================================
# NSE INDICES
# ============================================================

def download_nse_indices() -> pd.DataFrame:
    """
    Download currently available NSE indices.
    """

    try:
        session = requests.Session()

        # First visit NSE to obtain cookies
        session.get(
            "https://www.nseindia.com",
            headers=HEADERS,
            timeout=30
        )

        response = session.get(
            NSE_INDEX_URL,
            headers={
                **HEADERS,
                "Referer": "https://www.nseindia.com/",
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        records = data.get("data", [])

        if not records:
            return pd.DataFrame()

        df = pd.DataFrame(records)

        return df.reset_index(drop=True)

    except Exception as e:
        print(f"Error downloading NSE index universe: {e}")

        return pd.DataFrame()


def get_nse_indices(
    refresh: bool = False
) -> pd.DataFrame:
    """
    Get NSE index universe.

    Uses a cached CSV if available.
    """

    cache_file = UNIVERSE_DIR / "nse_indices.csv"

    if cache_file.exists() and not refresh:
        try:
            return pd.read_csv(cache_file)
        except Exception:
            pass

    df = download_nse_indices()

    if not df.empty:
        df.to_csv(cache_file, index=False)

    return df


# ============================================================
# YAHOO FINANCE SYMBOLS
# ============================================================

def nse_to_yahoo(symbol: str) -> str:
    """
    Convert NSE equity symbol to Yahoo Finance format.

    Example:
        RELIANCE -> RELIANCE.NS
    """

    symbol = str(symbol).strip().upper()

    if symbol.endswith(".NS"):
        return symbol

    return f"{symbol}.NS"


def index_to_yahoo(index_name: str) -> Optional[str]:
    """
    Convert common NSE index names to Yahoo Finance symbols.
    """

    mapping = {
        "NIFTY 50": "^NSEI",
        "NIFTY 100": "^CNX100",
        "NIFTY 200": "^CNX200",
        "NIFTY 500": "^CRSLDX",
        "NIFTY BANK": "^NSEBANK",
        "NIFTY IT": "^CNXIT",
        "NIFTY AUTO": "^CNXAUTO",
        "NIFTY PHARMA": "^CNXPHARMA",
        "NIFTY FMCG": "^CNXFMCG",
        "NIFTY METAL": "^CNXMETAL",
        "NIFTY REALTY": "^CNXREALTY",
        "NIFTY PSU BANK": "^CNXPSUBANK",
        "NIFTY PRIVATE BANK": "NIFTYPVTBANK.NS",
        "NIFTY FINANCIAL SERVICES": "NIFTY_FIN_SERVICE.NS",
        "NIFTY MIDCAP 50": "^NSEMDCP50",
        "NIFTY MIDCAP 100": "^CNXMidcap",
        "NIFTY SMALLCAP 100": "^CNXSC",
        "NIFTY SMALLCAP 250": "NIFTY_SMLCAP_250.NS",
        "NIFTY NEXT 50": "^NSMIDCP",
    }

    name = str(index_name).strip().upper()

    return mapping.get(name)


# ============================================================
# SEARCH
# ============================================================

def search_equities(
    query: str,
    limit: int = 20
) -> pd.DataFrame:
    """
    Search NSE equities by symbol or company name.
    """

    df = get_nse_equities()

    if df.empty:
        return df

    query = str(query).strip().upper()

    symbol_match = (
        df["SYMBOL"]
        .astype(str)
        .str.upper()
        .str.contains(query, na=False)
    )

    name_match = pd.Series(
        False,
        index=df.index
    )

    if "NAME OF COMPANY" in df.columns:
        name_match = (
            df["NAME OF COMPANY"]
            .astype(str)
            .str.upper()
            .str.contains(query, na=False)
        )

    result = df[symbol_match | name_match].copy()

    return result.head(limit).reset_index(drop=True)


def search_indices(
    query: str,
    limit: int = 20
) -> pd.DataFrame:
    """
    Search NSE indices by name.
    """

    df = get_nse_indices()

    if df.empty:
        return df

    query = str(query).strip().upper()

    possible_name_columns = [
        "index",
        "indexSymbol",
        "indexName",
    ]

    name_column = None

    for col in possible_name_columns:
        if col in df.columns:
            name_column = col
            break

    if name_column is None:
        return df.head(limit)

    result = df[
        df[name_column]
        .astype(str)
        .str.upper()
        .str.contains(query, na=False)
    ].copy()

    return result.head(limit).reset_index(drop=True)


# ============================================================
# COMBINED MARKET SEARCH
# ============================================================

def search_market(
    query: str,
    limit: int = 20
) -> dict:
    """
    Search both NSE equities and NSE indices.
    """

    equities = search_equities(
        query=query,
        limit=limit
    )

    indices = search_indices(
        query=query,
        limit=limit
    )

    return {
        "equities": equities,
        "indices": indices,
    }


# ============================================================
# QUICK TEST
# ============================================================

if __name__ == "__main__":

    print("\n" + "=" * 60)
    print("NSE MARKET UNIVERSE TEST")
    print("=" * 60)

    print("\nDownloading NSE equity universe...")

    equities = get_nse_equities()

    print(
        f"Equities available: {len(equities):,}"
    )

    if not equities.empty:
        print("\nFirst 10 equities:")

        columns = [
            col
            for col in [
                "SYMBOL",
                "NAME OF COMPANY",
                "SERIES"
            ]
            if col in equities.columns
        ]

        print(
            equities[columns].head(10).to_string(
                index=False
            )
        )

    print("\nDownloading NSE index universe...")

    indices = get_nse_indices()

    print(
        f"Indices available: {len(indices):,}"
    )

    if not indices.empty:
        print("\nFirst 10 indices:")

        print(
            indices.head(10).to_string(
                index=False
            )
        )

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)