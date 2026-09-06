import matplotlib.pyplot as plt

scenarios = [
    "Normal Market",
    "Moderate Crash",
    "Severe Crash",
    "Extreme Crash",
    "Historical Worst Day"
]

losses = [
    20000,
    50000,
    100000,
    200000,
    129804.66
]

remaining_values = [
    980000,
    950000,
    900000,
    800000,
    870195.34
]

plt.figure(figsize=(10, 6))

plt.bar(scenarios, losses)

plt.title("Nifty 50 Portfolio Stress Testing")
plt.xlabel("Stress Scenario")
plt.ylabel("Portfolio Loss (₹)")

plt.xticks(rotation=20)
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig("results/stress_testing.png", dpi=300)

plt.show()