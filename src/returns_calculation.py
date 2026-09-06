import pandas as pd

# Load cleaned data
data = pd.read_csv("data/nifty50_data.csv")

# Convert Close price to numeric
data["Close"] = pd.to_numeric(data["Close"], errors="coerce")

# Calculate daily returns
data["Daily_Return"] = data["Close"].pct_change()

# Remove missing values
data = data.dropna()

print(data.head())

print("\nReturn statistics:")
print(data["Daily_Return"].describe())