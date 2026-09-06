import pandas as pd
import yfinance as yf
from pathlib import Path


# ============================================================
# SETTINGS
# ============================================================

START_DATE = "2010-01-01"
TICKER = "^NSEI"


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FOLDER = PROJECT_ROOT / "data"

DATA_FOLDER.mkdir(exist_ok=True)

OUTPUT_FILE = DATA_FOLDER / "nifty50_data.csv"


# ============================================================
# DOWNLOAD DATA
# ============================================================

print("=" * 60)
print("NIFTY 50 HISTORICAL DATA FETCHER")
print("=" * 60)

print()
print("Downloading NIFTY 50 data...")
print(f"Start date: {START_DATE}")
print("End date: Latest available")
print()


data = yf.download(
    TICKER,
    start=START_DATE,
    auto_adjust=False,
    progress=True
)


# ============================================================
# CHECK DATA
# ============================================================

if data.empty:
    raise RuntimeError(
        "No data downloaded. Check your internet connection."
    )


# ============================================================
# CLEAN YFINANCE COLUMNS
# ============================================================

if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)


# ============================================================
# RESET DATE INDEX
# ============================================================

data = data.reset_index()


# ============================================================
# KEEP REQUIRED COLUMNS
# ============================================================

columns_to_keep = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]

data = data[
    [col for col in columns_to_keep if col in data.columns]
]


# ============================================================
# CLEAN DATA TYPES
# ============================================================

data["Date"] = pd.to_datetime(
    data["Date"],
    errors="coerce"
)

for column in [
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]:

    if column in data.columns:

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )


# ============================================================
# REMOVE INVALID DATA
# ============================================================

data = data.dropna(
    subset=["Date", "Close"]
)

data = data.drop_duplicates(
    subset=["Date"]
)

data = data.sort_values(
    "Date"
)


# ============================================================
# SAVE
# ============================================================

data.to_csv(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# RESULT
# ============================================================

print()
print("=" * 60)
print("DOWNLOAD COMPLETE")
print("=" * 60)

print()

print(
    f"Saved to: {OUTPUT_FILE}"
)

print(
    f"First date: {data['Date'].min().strftime('%Y-%m-%d')}"
)

print(
    f"Last date: {data['Date'].max().strftime('%Y-%m-%d')}"
)

print(
    f"Total observations: {len(data):,}"
)

print()

print("Columns:")
print(", ".join(data.columns))

print()
print("=" * 60)