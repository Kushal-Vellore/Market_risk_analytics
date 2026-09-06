import pandas as pd
import numpy as np

from config import (
    PORTFOLIO_VALUE,
    CONFIDENCE_LEVEL_95,
    CONFIDENCE_LEVEL_99,
    MONTE_CARLO_SIMULATIONS
)


# ==============================
# Load Data
# ==============================

data = pd.read_csv("data/nifty_returns.csv")

returns = data["Daily_Return"].dropna()


# ==============================
# Calculate Parameters
# ==============================

mean_return = returns.mean()

daily_volatility = returns.std()


# ==============================
# Monte Carlo Simulation
# ==============================

np.random.seed(42)

simulated_returns = np.random.normal(
    mean_return,
    daily_volatility,
    MONTE_CARLO_SIMULATIONS
)


# ==============================
# Calculate VaR
# ==============================

var_95_return = np.percentile(
    simulated_returns,
    (1 - CONFIDENCE_LEVEL_95) * 100
)

var_99_return = np.percentile(
    simulated_returns,
    (1 - CONFIDENCE_LEVEL_99) * 100
)


# Convert to ₹ loss

var_95_loss = abs(
    PORTFOLIO_VALUE * var_95_return
)

var_99_loss = abs(
    PORTFOLIO_VALUE * var_99_return
)


# ==============================
# Save Distribution
# ==============================

import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))

plt.hist(
    simulated_returns,
    bins=100,
    alpha=0.7
)

plt.axvline(
    var_95_return,
    linestyle="--",
    label="95% VaR"
)

plt.axvline(
    var_99_return,
    linestyle="--",
    label="99% VaR"
)

plt.title("Monte Carlo Simulated Returns")

plt.xlabel("Daily Return")

plt.ylabel("Frequency")

plt.legend()

plt.tight_layout()

plt.savefig(
    "results/monte_carlo_distribution.png",
    dpi=300
)

plt.close()


# ==============================
# Results
# ==============================

print("Monte Carlo VaR Analysis")
print("========================")
print()

print(f"Portfolio Value: ₹{PORTFOLIO_VALUE:,.0f}")

print(
    f"Number of Simulations: "
    f"{MONTE_CARLO_SIMULATIONS:,}"
)

print()

print(
    f"Mean Return: "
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
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}% Monte Carlo VaR: "
    f"₹{var_95_loss:,.2f}"
)

print()

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% VaR Return: "
    f"{var_99_return * 100:.2f}%"
)

print(
    f"{CONFIDENCE_LEVEL_99 * 100:.0f}% Monte Carlo VaR: "
    f"₹{var_99_loss:,.2f}"
)