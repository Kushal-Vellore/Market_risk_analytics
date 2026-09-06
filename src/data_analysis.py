import pandas as pd

# Load saved market data
data = pd.read_csv("data/nifty50_data.csv")

# Convert price columns into numbers
price_columns = ["Close", "High", "Low", "Open", "Volume"]

for column in price_columns:
    data[column] = pd.to_numeric(data[column], errors="coerce")

# Remove empty rows
data = data.dropna()

print(data.head())

print("\nDataset information:")
print(data.info())