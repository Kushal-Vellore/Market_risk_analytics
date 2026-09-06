import pandas as pd
import numpy as np

from config import PORTFOLIO_VALUE


# ==============================
# Load Data
# ==============================

data = pd.read_csv("data/nifty_returns.csv")

returns = data["Daily_Return"].dropna()


# ==============================
# Volatility Calculation
# ==============================

daily_volatility = returns.std()

annualized_volatility = (
    daily_volatility * np.sqrt(252)
)


# ==============================
# Results
# ==============================

print("Volatility Analysis")
print("===================")
print()

print(
    f"Daily Volatility: "
    f"{daily_volatility:.6f}"
)

print(
    f"Daily Volatility (%): "
    f"{daily_volatility * 100:.2f}%"
)

print()

print(
    f"Annualized Volatility: "
    f"{annualized_volatility:.6f}"
)

print(
    f"Annualized Volatility (%): "
    f"{annualized_volatility * 100:.2f}%"
)