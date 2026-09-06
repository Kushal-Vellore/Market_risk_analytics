import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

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
# Historical VaR
# ==============================

historical_95 = abs(
    PORTFOLIO_VALUE *
    np.percentile(
        returns,
        (1 - CONFIDENCE_LEVEL_95) * 100
    )
)

historical_99 = abs(
    PORTFOLIO_VALUE *
    np.percentile(
        returns,
        (1 - CONFIDENCE_LEVEL_99) * 100
    )
)


# ==============================
# Parametric VaR
# ==============================

mean_return = returns.mean()

volatility = returns.std()

z_95 = norm.ppf(CONFIDENCE_LEVEL_95)

z_99 = norm.ppf(CONFIDENCE_LEVEL_99)


parametric_95 = abs(
    PORTFOLIO_VALUE *
    (mean_return - z_95 * volatility)
)

parametric_99 = abs(
    PORTFOLIO_VALUE *
    (mean_return - z_99 * volatility)
)


# ==============================
# Monte Carlo VaR
# ==============================

np.random.seed(42)

simulated_returns = np.random.normal(
    mean_return,
    volatility,
    MONTE_CARLO_SIMULATIONS
)


monte_carlo_95 = abs(
    PORTFOLIO_VALUE *
    np.percentile(
        simulated_returns,
        (1 - CONFIDENCE_LEVEL_95) * 100
    )
)

monte_carlo_99 = abs(
    PORTFOLIO_VALUE *
    np.percentile(
        simulated_returns,
        (1 - CONFIDENCE_LEVEL_99) * 100
    )
)


# ==============================
# Comparison Table
# ==============================

methods = [
    "Historical",
    "Parametric",
    "Monte Carlo"
]

var_95 = [
    historical_95,
    parametric_95,
    monte_carlo_95
]

var_99 = [
    historical_99,
    parametric_99,
    monte_carlo_99
]


print("VaR Comparison")
print("==============")
print()

print(
    f"{'Method':<15}"
    f"{'95% VaR':>15}"
    f"{'99% VaR':>15}"
)

print("-" * 45)


for method, value_95, value_99 in zip(
    methods,
    var_95,
    var_99
):

    print(
        f"{method:<15}"
        f"₹{value_95:>13,.2f}"
        f"₹{value_99:>13,.2f}"
    )


# ==============================
# 95% Chart
# ==============================

plt.figure(figsize=(10, 6))

bars = plt.bar(
    methods,
    var_95
)

plt.title(
    "95% VaR Comparison"
)

plt.xlabel(
    "Method"
)

plt.ylabel(
    "VaR (₹)"
)


for bar, value in zip(bars, var_95):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"₹{value:,.0f}",
        ha="center",
        va="bottom"
    )


plt.tight_layout()

plt.savefig(
    "results/var_comparison_95.png",
    dpi=300
)

plt.close()


# ==============================
# 99% Chart
# ==============================

plt.figure(figsize=(10, 6))

bars = plt.bar(
    methods,
    var_99
)

plt.title(
    "99% VaR Comparison"
)

plt.xlabel(
    "Method"
)

plt.ylabel(
    "VaR (₹)"
)


for bar, value in zip(bars, var_99):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"₹{value:,.0f}",
        ha="center",
        va="bottom"
    )


plt.tight_layout()

plt.savefig(
    "results/var_comparison_99.png",
    dpi=300
)

plt.close()