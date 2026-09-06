import pandas as pd
import matplotlib.pyplot as plt

from config import PORTFOLIO_VALUE


# ==============================
# Load Data
# ==============================

data = pd.read_csv("data/nifty_returns.csv")

returns = data["Daily_Return"].dropna()


# ==============================
# Stress Scenarios
# ==============================

scenarios = {
    "Normal\n(-2%)": -0.02,
    "Moderate\n(-5%)": -0.05,
    "Severe\n(-10%)": -0.10,
    "Extreme\n(-20%)": -0.20
}


# ==============================
# Calculate Scenario Losses
# ==============================

scenario_names = []

losses = []


for scenario, return_value in scenarios.items():

    loss = abs(
        PORTFOLIO_VALUE * return_value
    )

    scenario_names.append(scenario)

    losses.append(loss)


# ==============================
# Historical Worst Day
# ==============================

worst_return = returns.min()

worst_loss = abs(
    PORTFOLIO_VALUE * worst_return
)


scenario_names.append(
    f"Historical Worst Day\n"
    f"({worst_return * 100:.2f}%)"
)

losses.append(worst_loss)


# ==============================
# Create Chart
# ==============================

plt.figure(figsize=(10, 6))

bars = plt.bar(
    scenario_names,
    losses
)


plt.title(
    "Nifty 50 Portfolio Stress Testing"
)

plt.xlabel(
    "Stress Scenario"
)

plt.ylabel(
    "Portfolio Loss (₹)"
)


# ==============================
# Add Values
# ==============================

for bar, loss in zip(bars, losses):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"₹{loss:,.0f}",
        ha="center",
        va="bottom"
    )


plt.grid(
    axis="y",
    alpha=0.3
)

plt.tight_layout()


# ==============================
# Save Chart
# ==============================

plt.savefig(
    "results/stress_testing.png",
    dpi=300
)

plt.close()


# ==============================
# Results
# ==============================

print("Stress Testing Analysis")
print("=======================")
print()

print(
    f"Portfolio Value: "
    f"₹{PORTFOLIO_VALUE:,.0f}"
)

print()

for scenario, loss in zip(
    scenario_names,
    losses
):

    print(
        f"{scenario.replace(chr(10), ' ')}: "
        f"₹{loss:,.2f}"
    )