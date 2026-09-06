import pandas as pd
import numpy as np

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
# Historical VaR Calculation
# ==============================

var_95_return = np.percentile(
    returns,
    (1 - CONFIDENCE_LEVEL_95) * 100
)

var_99_return = np.percentile(
    returns,
    (1 - CONFIDENCE_LEVEL_99) * 100
)


# Convert return VaR into ₹ loss

var_95_loss = abs(PORTFOLIO_VALUE * var_95_return)

var_99_loss = abs(PORTFOLIO_VALUE * var_99_return)


# ==============================
# Results
# ==============================

print("Historical VaR Analysis")
print("========================")
print()

print(f"Portfolio Value: ₹{PORTFOLIO_VALUE:,.0f}")
print()

print(
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}% VaR Return: "
    f"{var_95_return * 100:.2f}%"
)

print(
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}% Historical VaR: "
    f"₹{var_95_loss:,.2f}"
)

print()

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% VaR Return: "
    f"{var_99_return * 100:.2f}%"
)

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% Historical VaR: "
    f"₹{var_99_loss:,.2f}"
)