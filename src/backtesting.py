import pandas as pd
import numpy as np
from scipy.stats import chi2

from config import (
    PORTFOLIO_VALUE,
    CONFIDENCE_LEVEL_95
)


# ==============================
# Load Data
# ==============================

data = pd.read_csv("data/nifty_returns.csv")

returns = data["Daily_Return"].dropna().reset_index(drop=True)


# ==============================
# Rolling Historical VaR
# ==============================

window = 250

var_returns = []

actual_returns = []


for i in range(window, len(returns)):

    historical_window = returns.iloc[
        i - window:i
    ]

    var_return = np.percentile(
        historical_window,
        (1 - CONFIDENCE_LEVEL_95) * 100
    )

    var_returns.append(var_return)

    actual_returns.append(
        returns.iloc[i]
    )


var_returns = np.array(var_returns)

actual_returns = np.array(actual_returns)


# ==============================
# Backtesting
# ==============================

breaches = actual_returns < var_returns

actual_breaches = breaches.sum()

observations = len(actual_returns)

expected_breaches = (
    observations *
    (1 - CONFIDENCE_LEVEL_95)
)

actual_breach_rate = (
    actual_breaches / observations
)

expected_breach_rate = (
    1 - CONFIDENCE_LEVEL_95
)


# ==============================
# Kupiec Test
# ==============================

x = actual_breaches

n = observations

p = expected_breach_rate

phat = x / n


if x == 0:

    log_likelihood_null = (
        (n - x) * np.log(1 - p)
    )

else:

    log_likelihood_null = (
        x * np.log(p)
        + (n - x) * np.log(1 - p)
    )


if x == 0:

    log_likelihood_alt = (
        n * np.log(1 - phat)
    )

elif x == n:

    log_likelihood_alt = (
        n * np.log(phat)
    )

else:

    log_likelihood_alt = (
        x * np.log(phat)
        + (n - x) * np.log(1 - phat)
    )


likelihood_ratio = -2 * (
    log_likelihood_null
    - log_likelihood_alt
)


p_value = 1 - chi2.cdf(
    likelihood_ratio,
    df=1
)


# ==============================
# Results
# ==============================

print("VaR Backtesting Results")
print("=======================")
print()

print(
    f"Portfolio Value: "
    f"₹{PORTFOLIO_VALUE:,.0f}"
)

print(
    f"Backtesting observations: "
    f"{observations}"
)

print(
    f"VaR confidence level: "
    f"{CONFIDENCE_LEVEL_95 * 100:.0f}%"
)

print(
    f"Expected breaches: "
    f"{expected_breaches:.0f}"
)

print(
    f"Actual breaches: "
    f"{actual_breaches}"
)

print(
    f"Actual breach rate: "
    f"{actual_breach_rate * 100:.2f}%"
)

print(
    f"Expected breach rate: "
    f"{expected_breach_rate * 100:.2f}%"
)

print()

print("Kupiec Test")
print("-----------")

print(
    f"Likelihood Ratio: "
    f"{likelihood_ratio:.4f}"
)

print(
    f"P-value: "
    f"{p_value:.4f}"
)

if p_value > 0.05:

    print(
        "Result: VaR model PASSES the Kupiec test"
    )

else:

    print(
        "Result: VaR model FAILS the Kupiec test"
    )