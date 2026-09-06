import yfinance as yf

print("Downloading Nifty data...")

nifty = yf.download(
    "^NSEI",
    start="2020-01-01",
    end="2026-01-01"
)

print("Saving data...")

nifty.to_csv("data/nifty50_data.csv")

print("Data saved successfully!")
print(nifty.head())