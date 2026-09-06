import pandas as pd
import numpy as np
from scipy.stats import norm

from config import (
    PORTFOLIO_VALUE,
    CONFIDENCE_LEVEL_95,
    CONFIDENCE_LEVEL_99
)


# ==============================
# Load Data
# ==============================

data = pd.read_csv("data/nifty_returns.csv")

returns = data["Daily_Return"].dropna()


# ==============================
# Calculate Mean and Volatility
# ==============================

mean_return = returns.mean()

daily_volatility = returns.std()


# ==============================
# Calculate Z-Scores Dynamically
# ==============================

z_95 = norm.ppf(CONFIDENCE_LEVEL_95)

z_99 = norm.ppf(CONFIDENCE_LEVEL_99)


# ==============================
# Parametric VaR
# ==============================

var_95_return = mean_return - z_95 * daily_volatility

var_99_return = mean_return - z_99 * daily_volatility


# Convert to ₹ loss

var_95_loss = abs(PORTFOLIO_VALUE * var_95_return)

var_99_loss = abs(PORTFOLIO_VALUE * var_99_return)


# ==============================
# Results
# ==============================

print("Parametric VaR Analysis")
print("=======================")
print()

print(f"Portfolio Value: ₹{PORTFOLIO_VALUE:,.0f}")

print(
    f"Mean Daily Return: "
    f"{mean_return * 100:.4f}%"
)

print(
    f"Daily Volatility: "
    f"{daily_volatility * 100:.2f}%"
)

print()

print(
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}% VaR Return: "
    f"{var_95_return * 100:.2f}%"
)

print(
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}% Parametric VaR: "
    f"₹{var_95_loss:,.2f}"
)

print()

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% VaR Return: "
    f"{var_99_return * 100:.2f}%"
)

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% Parametric VaR: "
    f"₹{var_99_loss:,.2f}"
)