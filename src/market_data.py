"""
Market Data Engine

Downloads historical price data for:
- NSE stocks
- NSE indices

Uses Yahoo Finance through yfinance.
"""

import yfinance as yf
import pandas as pd
from pathlib import Path
import re


# ============================================================
# DIRECTORIES
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
MARKET_DATA_DIR = DATA_DIR / "market_data"

MARKET_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# SYMBOL CLEANING
# ============================================================

def clean_symbol(symbol: str) -> str:
    """
    Clean an NSE symbol.
    """

    symbol = str(symbol).strip().upper()

    return symbol


# ============================================================
# YAHOO SYMBOL
# ============================================================

def get_yahoo_symbol(
    symbol: str,
    asset_type: str = "Stock"
) -> str:
    """
    Convert an NSE symbol into a Yahoo Finance symbol.
    """

    symbol = clean_symbol(symbol)

    if asset_type == "Index":
        return symbol

    if symbol.endswith(".NS"):
        return symbol

    return f"{symbol}.NS"


# ============================================================
# FILE NAME
# ============================================================

def get_cache_file(
    symbol: str,
    asset_type: str
) -> Path:

    safe_symbol = re.sub(
        r"[^A-Za-z0-9_.-]",
        "_",
        symbol
    )

    return (
        MARKET_DATA_DIR /
        f"{asset_type}_{safe_symbol}.csv"
    )


# ============================================================
# DOWNLOAD DATA
# ============================================================

def download_market_data(
    symbol: str,
    asset_type: str = "Stock",
    period: str = "10y"
) -> pd.DataFrame:
    """
    Download historical market data.

    Parameters
    ----------
    symbol:
        Yahoo Finance symbol.

    asset_type:
        Stock or Index.

    period:
        Yahoo Finance period such as:
        5y, 10y, 15y, max
    """

    yahoo_symbol = get_yahoo_symbol(
        symbol,
        asset_type
    )

    print(
        f"Downloading {yahoo_symbol}..."
    )

    try:

        data = yf.download(
            yahoo_symbol,
            period=period,
            auto_adjust=False,
            progress=False
        )

        if data is None or data.empty:

            print(
                f"No data found for {yahoo_symbol}"
            )

            return pd.DataFrame()

        # ----------------------------------------------------
        # Handle MultiIndex columns
        # ----------------------------------------------------

        if isinstance(
            data.columns,
            pd.MultiIndex
        ):

            data.columns = [
                column[0]
                for column in data.columns
            ]

        # ----------------------------------------------------
        # Reset index
        # ----------------------------------------------------

        data = data.reset_index()

        # ----------------------------------------------------
        # Standardize Date
        # ----------------------------------------------------

        if "Date" in data.columns:

            data["Date"] = pd.to_datetime(
                data["Date"],
                errors="coerce"
            )

        # ----------------------------------------------------
        # Find closing price
        # ----------------------------------------------------

        if "Close" not in data.columns:

            print(
                f"Close price unavailable for {yahoo_symbol}"
            )

            return pd.DataFrame()

        data["Close"] = pd.to_numeric(
            data["Close"],
            errors="coerce"
        )

        data = data.dropna(
            subset=["Close"]
        )

        # ----------------------------------------------------
        # Calculate returns
        # ----------------------------------------------------

        data["Return"] = (
            data["Close"]
            .pct_change()
        )

        data = data.replace(
            [float("inf"), float("-inf")],
            pd.NA
        )

        data = data.dropna(
            subset=["Return"]
        )

        # ----------------------------------------------------
        # Sort
        # ----------------------------------------------------

        if "Date" in data.columns:

            data = (
                data
                .sort_values("Date")
                .reset_index(drop=True)
            )

        return data

    except Exception as e:

        print(
            f"Error downloading {yahoo_symbol}: {e}"
        )

        return pd.DataFrame()


# ============================================================
# CACHED DATA
# ============================================================

def get_market_data(
    symbol: str,
    asset_type: str = "Stock",
    period: str = "10y",
    force_refresh: bool = False
) -> pd.DataFrame:

    yahoo_symbol = get_yahoo_symbol(
        symbol,
        asset_type
    )

    cache_file = get_cache_file(
        yahoo_symbol,
        asset_type
    )

    data = pd.DataFrame()

    # --------------------------------------------------------
    # LOAD CACHE
    # --------------------------------------------------------

    if cache_file.exists() and not force_refresh:

        try:
            data = pd.read_csv(cache_file)

            if "Date" in data.columns:
                data["Date"] = pd.to_datetime(
                    data["Date"],
                    errors="coerce"
                )

            data = data.dropna(
                subset=["Date"]
            ).copy()

        except Exception:
            data = pd.DataFrame()

    # --------------------------------------------------------
    # CHECK WHETHER CACHE CONTAINS ENOUGH HISTORY
    # --------------------------------------------------------

    required_years = {
        "5y": 5,
        "10y": 10,
        "15y": 15
    }.get(period)

    cache_is_sufficient = not data.empty

    if required_years is not None and not data.empty:

        available_years = (
            data["Date"].max() - data["Date"].min()
        ).days / 365.25

        cache_is_sufficient = (
            available_years >= required_years
        )

    # --------------------------------------------------------
    # DOWNLOAD IF CACHE IS MISSING OR TOO SHORT
    # --------------------------------------------------------

    if (
        data.empty
        or not cache_is_sufficient
        or force_refresh
    ):

        data = download_market_data(
            symbol=yahoo_symbol,
            asset_type=asset_type,
            period="max"
        )

        if not data.empty:
            data.to_csv(
                cache_file,
                index=False
            )

    # --------------------------------------------------------
    # APPLY REQUESTED PERIOD
    # --------------------------------------------------------

    if (
        not data.empty
        and "Date" in data.columns
        and period != "max"
    ):

        years = {
            "5y": 5,
            "10y": 10,
            "15y": 15
        }.get(period)

        if years is not None:

            end_date = data["Date"].max()

            start_date = (
                end_date -
                pd.DateOffset(years=years)
            )

            data = data[
                data["Date"] >= start_date
            ].copy()

    return data.reset_index(drop=True)
    """
    Get market data.

    Uses locally cached data whenever possible.
    """

    yahoo_symbol = get_yahoo_symbol(
        symbol,
        asset_type
    )

    cache_file = get_cache_file(
        yahoo_symbol,
        asset_type
    )

    # --------------------------------------------------------
    # Load cache
    # --------------------------------------------------------

    if (
        cache_file.exists()
        and not force_refresh
    ):

        try:

            data = pd.read_csv(
                cache_file
            )

            if "Date" in data.columns:

                data["Date"] = pd.to_datetime(
                    data["Date"],
                    errors="coerce"
                )

            return data

        except Exception:

            pass

    # --------------------------------------------------------
    # Download
    # --------------------------------------------------------

    data = download_market_data(
        symbol=yahoo_symbol,
        asset_type=asset_type,
        period=period
    )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    if not data.empty:

        data.to_csv(
            cache_file,
            index=False
        )

    return data


# ============================================================
# VALIDATE DATA
# ============================================================

def validate_market_data(
    data: pd.DataFrame
) -> bool:
    """
    Check whether market data is usable.
    """

    if data is None:

        return False

    if data.empty:

        return False

    if "Close" not in data.columns:

        return False

    if "Return" not in data.columns:

        return False

    if len(data) < 300:

        return False

    return True


# ============================================================
# QUICK TEST
# ============================================================

if __name__ == "__main__":

    print(
        "\n"
        + "=" * 60
    )

    print(
        "MARKET DATA ENGINE TEST"
    )

    print(
        "=" * 60
    )

    # --------------------------------------------------------
    # Test stock
    # --------------------------------------------------------

    print(
        "\nTesting RELIANCE..."
    )

    reliance = get_market_data(
        symbol="RELIANCE",
        asset_type="Stock",
        period="5y"
    )

    if validate_market_data(reliance):

        print(
            "RELIANCE: SUCCESS"
        )

        print(
            f"Observations: {len(reliance):,}"
        )

        print(
            reliance[
                ["Date", "Close", "Return"]
            ].tail()
        )

    else:

        print(
            "RELIANCE: FAILED"
        )

    # --------------------------------------------------------
    # Test index
    # --------------------------------------------------------

    print(
        "\nTesting NIFTY 50..."
    )

    nifty = get_market_data(
        symbol="^NSEI",
        asset_type="Index",
        period="5y"
    )

    if validate_market_data(nifty):

        print(
            "NIFTY 50: SUCCESS"
        )

        print(
            f"Observations: {len(nifty):,}"
        )

        print(
            nifty[
                ["Date", "Close", "Return"]
            ].tail()
        )

    else:

        print(
            "NIFTY 50: FAILED"
        )

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TEST COMPLETE"
    )

    print(
        "=" * 60
    )