import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load returns data
data = pd.read_csv("data/nifty_returns.csv")

# Convert returns to percentage
returns = data["Daily_Return"].dropna() * 100

# Rolling window
window = 250

# Calculate rolling Historical VaR
var_95 = returns.rolling(window).quantile(0.05)

# Identify VaR breaches
breaches = returns < var_95

# Create plot
plt.figure(figsize=(12, 6))

plt.plot(
    returns.index,
    returns,
    label="Actual Daily Return",
    linewidth=0.7
)

plt.plot(
    var_95.index,
    var_95,
    label="95% Historical VaR",
    linestyle="--",
    linewidth=1.5
)

# Plot breaches
plt.scatter(
    returns.index[breaches],
    returns[breaches],
    label="VaR Breach",
    marker="x",
    s=30
)

plt.title("Nifty 50 VaR Backtesting")
plt.xlabel("Trading Day")
plt.ylabel("Return (%)")

plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()

# Save result
plt.savefig("results/var_backtesting.png", dpi=300)

plt.show()