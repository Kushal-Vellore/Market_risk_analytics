
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt




from scipy.stats import chi2, norm
from src.nse_universe import (
    get_nse_equities,
    get_nse_indices,
    search_equities,
    search_indices,
    nse_to_yahoo,
    index_to_yahoo
)

from src.market_selector import search_market_assets
from src.market_data import get_market_data, validate_market_data


# ============================================================
# PAGE CONFIGURATION
# ============================================================


st.set_page_config(
    
    page_title="Portfolio Risk Analytics & VaR Dashboard",
    page_icon="📊",
    layout="wide"
)

st.markdown(
    """
    <style>

    /* ============================================================
       MAIN CONTENT — REMOVE EXCESSIVE TOP SPACE
       ============================================================ */

    [data-testid="stMainBlockContainer"] {
        padding-top: 0.5rem !important;
    }

    .stMainBlockContainer {
        padding-top: 0.5rem !important;
    }

    [data-testid="stAppViewContainer"] main {
        padding-top: 0 !important;
    }


    /* ============================================================
       SIDEBAR — MOVE CONTENT UP
       ============================================================ */

    section[data-testid="stSidebar"] {
        padding: 0 !important;
    }

    section[data-testid="stSidebar"] > div {
        padding: 0 !important;
    }

    div[data-testid="stSidebarContent"] {
        padding-top: 0 !important;
    }

    div[data-testid="stSidebarUserContent"] {
        padding-top: 0 !important;
    }


    /* ============================================================
       SIDEBAR TITLE — REMOVE DEFAULT TOP MARGIN
       ============================================================ */

    section[data-testid="stSidebar"] h1:first-of-type {
        margin-top: 0 !important;
        padding-top: 0 !important;
    }


    /* ============================================================
       INFO MESSAGE — KEEP IT FULLY VISIBLE
       ============================================================ */

    [data-testid="stAlert"] {
        margin-top: 0.5rem !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# ============================================================
# CONSTANTS
# ============================================================


TRADING_DAYS = 252

CONFIDENCE_95 = 0.95
CONFIDENCE_99 = 0.99

Z_95 = norm.ppf(1 - CONFIDENCE_95)
Z_99 = norm.ppf(1 - CONFIDENCE_99)




# ============================================================
# LOAD DATA
# ============================================================


@st.cache_data
def load_data():


    data = pd.read_csv("data/nifty50_data.csv")


    # Detect Date column
    if "Date" not in data.columns:


        for col in data.columns:


            if str(col).strip().lower() == "date":


                data = data.rename(
                    columns={col: "Date"}
                )


                break


    numeric_columns = [
        "Price",
        "Close",
        "High",
        "Low",
        "Open",
        "Volume"
    ]


    for column in numeric_columns:


        if column in data.columns:


            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )


    return data




data = load_data()




# ============================================================
# DATA VALIDATION
# ============================================================


if "Close" not in data.columns:


    st.error(
        "The dataset does not contain a 'Close' column."
    )


    st.stop()




price_column = "Close"


data = data.dropna(
    subset=[price_column]
).copy()




# ============================================================
# DATE HANDLING
# ============================================================


has_date = False


if "Date" in data.columns:


    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )


    if data["Date"].notna().sum() > 0:


        has_date = True


        data = (
            data
            .sort_values("Date")
            .reset_index(drop=True)
        )




# ============================================================
# RETURN CALCULATION
# ============================================================


data["Return"] = data[price_column].pct_change()


data = data.replace(
    [np.inf, -np.inf],
    np.nan
)


data = data.dropna(
    subset=["Return"]
).copy()


returns = data["Return"].copy()




if len(returns) < 300:


    st.error(
        "Not enough historical observations for reliable risk analysis."
    )


    st.stop()




# ============================================================
# SIDEBAR
# ============================================================


st.sidebar.title("⚙️ Risk Parameters")

# ============================================================
# ANALYSIS MODE
# ============================================================

analysis_mode = "Portfolio"

if True:
    st.sidebar.subheader("Portfolio Builder")
    st.sidebar.caption("Build your portfolio and assign weights.")
    

    st.sidebar.markdown("**Portfolio Holdings**")
    portfolio_stocks = st.sidebar.multiselect(
    "Select Stocks",
    options=get_nse_equities()["SYMBOL"].dropna().tolist(),
    placeholder="Choose stocks..."
  )

    portfolio_weights = {}

    for stock in portfolio_stocks:
        portfolio_weights[stock] = st.sidebar.number_input(
            f"{stock} Weight (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=5.0
        )

    total_weight = sum(portfolio_weights.values())

st.sidebar.metric(
    "Portfolio Weight",
    f"{total_weight:.1f}%"
)

if abs(total_weight - 100) > 0.01:
    st.sidebar.warning("Total must equal 100%")
else:
    st.sidebar.success("Portfolio fully allocated")

st.sidebar.subheader("Benchmark")

benchmark_type = st.sidebar.selectbox(
    "Asset Type",
    ["NSE Index", "NSE Stock"]
)

if benchmark_type == "NSE Index":

    benchmark_options = [
        "Nifty 50",
        "Nifty Bank",
        "Nifty 100",
        "Nifty Midcap 100",
        "Nifty Smallcap 100",
        "Nifty IT",
        "Nifty Pharma",
        "Nifty Auto",
        "Nifty FMCG",
        "Nifty Realty",
        "Nifty Energy",
        "Nifty Metal",
        "Nifty PSU Bank",
        "Nifty Private Bank",
        "Nifty Financial Services"
    ]

else:

    stock_data = get_nse_equities()

    benchmark_options = (
        stock_data["SYMBOL"]
        .dropna()
        .astype(str)
        .tolist()
    )

benchmark = st.sidebar.selectbox(
    "Select Benchmark",
    benchmark_options
)
selected_asset = None
selected_asset_type = None
selected_yahoo_symbol = None


# ============================================================
# STOCK SEARCH
# ============================================================

asset_type = "NSE Stock"
if asset_type == "NSE Stock":

    

# ============================================================
# SELECTED ASSET DISPLAY
# ============================================================

 if selected_asset:
    st.sidebar.caption(f"Selected: {selected_asset}")


portfolio_value = st.sidebar.number_input(
    "Portfolio Value (₹)",
    min_value=10000,
    max_value=1000000000,
    value=1000000,
    step=100000
)



st.sidebar.markdown("**Risk Settings**")
confidence_level = st.sidebar.selectbox(
    "Primary VaR Confidence Level",
    ["95%", "99%"],
    index=0
)

st.sidebar.markdown("**Stress Test Scenario**")

stress_scenarios = {
    "Normal Market": -2.0,
    "2008 Global Financial Crisis": -20.0,
    "2015 China / Global Selloff": -10.0,
    "2018 IL&FS / Credit Crisis": -8.0,
    "2020 COVID-19 Crash": -23.0,
    "2022 Russia–Ukraine Shock": -8.0,
    "Custom Scenario": None
}

selected_stress_scenario = st.sidebar.selectbox(
    "Select Scenario",
    list(stress_scenarios.keys()),
    index=0
)

if selected_stress_scenario == "Custom Scenario":

    custom_stress = st.sidebar.number_input(
        "Market Shock (%)",
        min_value=-100.0,
        max_value=0.0,
        value=-10.0,
        step=1.0
    )

    selected_stress_shock = custom_stress

else:

    selected_stress_shock = stress_scenarios[
        selected_stress_scenario
    ]

st.sidebar.caption(
    f"Market shock: {selected_stress_shock:.1f}%"
)


simulation_count = st.sidebar.selectbox(
    "Monte Carlo Simulations",
    [5000, 10000, 25000],
    index=1
)




backtest_window = st.sidebar.selectbox(
    "VaR Backtesting Window",
    [100, 250, 500],
    index=1
)




analysis_period = st.sidebar.selectbox(
    "Historical Analysis Period",
    [
        "5 Years",
        "10 Years",
        "15 Years",
        "Full History"
    ],
    index=1
)




st.sidebar.markdown("---")


st.sidebar.markdown(
    """
    ### Models included


    • Historical VaR  
    • Parametric VaR  
    • Monte Carlo VaR  
    • VaR Backtesting  
    • Kupiec POF Test  
    • Christoffersen Test  
    • Conditional Coverage Test  
    • Stress Testing
    """
)

# ============================================================
# LOAD PORTFOLIO MARKET DATA
# ============================================================

# Always load maximum available history.
# The selected analysis period is applied later.
data_period = {
    "5 Years": "5y",
    "10 Years": "10y",
    "15 Years": "15y",
    "Full History": "max"
}[analysis_period]


# ------------------------------------------------------------
# VALIDATE PORTFOLIO
# ------------------------------------------------------------

if not portfolio_stocks:
    st.markdown(
        '<div style="height: 2rem;"></div>',
        unsafe_allow_html=True
    )

    st.info("Select at least one stock to build your portfolio.")

    st.stop()


if abs(total_weight - 100) > 0.01:
    st.warning(
        f"Portfolio weights must equal 100%. "
        f"Current allocation: {total_weight:.1f}%"
    )
    st.stop()


# ------------------------------------------------------------
# LOAD EACH STOCK
# ------------------------------------------------------------

portfolio_price_data = {}

for stock in portfolio_stocks:

    yahoo_symbol = nse_to_yahoo(stock)

    stock_data = get_market_data(
        symbol=yahoo_symbol,
        asset_type="Stock",
        period=data_period
    )

    if stock_data.empty:
        st.error(
            f"Could not load market data for {stock}."
        )
        st.stop()

    if "Date" not in stock_data.columns:
        st.error(
            f"No Date column available for {stock}."
        )
        st.stop()

    if "Close" not in stock_data.columns:
        st.error(
            f"No Close price available for {stock}."
        )
        st.stop()

    stock_data["Date"] = pd.to_datetime(
        stock_data["Date"],
        errors="coerce"
    )

    stock_data["Close"] = pd.to_numeric(
        stock_data["Close"],
        errors="coerce"
    )

    stock_data = stock_data.dropna(
        subset=["Date", "Close"]
    ).copy()

    stock_data = (
        stock_data
        .sort_values("Date")
        .drop_duplicates("Date")
        .reset_index(drop=True)
    )

    stock_data["Return"] = (
        stock_data["Close"].pct_change()
    )

    stock_data = stock_data.dropna(
        subset=["Return"]
    ).copy()

    portfolio_price_data[stock] = stock_data[
        ["Date", "Return"]
    ].copy()


# ------------------------------------------------------------
# COMBINE STOCK RETURNS
# ------------------------------------------------------------

portfolio_returns = None

for stock, stock_data in portfolio_price_data.items():

    stock_returns = stock_data.rename(
        columns={
            "Return": stock
        }
    )

    if portfolio_returns is None:

        portfolio_returns = stock_returns

    else:

        portfolio_returns = portfolio_returns.merge(
            stock_returns,
            on="Date",
            how="inner"
        )


# ------------------------------------------------------------
# CALCULATE WEIGHTED PORTFOLIO RETURN
# ------------------------------------------------------------

portfolio_returns["Portfolio Return"] = 0.0

for stock in portfolio_stocks:

    weight = portfolio_weights[stock] / 100.0

    portfolio_returns["Portfolio Return"] += (
        portfolio_returns[stock] * weight
    )


portfolio_returns = portfolio_returns.sort_values(
    "Date"
).reset_index(drop=True)


if len(portfolio_returns) < 300:

    st.error(
        "The selected portfolio does not have enough "
        "common historical observations for reliable risk analysis."
    )

    st.stop()


# ============================================================
# LOAD BENCHMARK DATA
# ============================================================

benchmark_data = pd.DataFrame()

if analysis_mode == "Portfolio":

    if benchmark_type == "NSE Index":
     benchmark_symbol = index_to_yahoo(benchmark)
    else:
     benchmark_symbol = nse_to_yahoo(benchmark)

    benchmark_data = get_market_data(
    symbol=benchmark_symbol,
    asset_type="Index" if benchmark_type == "NSE Index" else "Stock",
    period=data_period
      )
     

    if benchmark_data.empty:
        st.warning(
            f"Could not load benchmark data for {benchmark}."
        )
    else:
        benchmark_data["Close"] = pd.to_numeric(
            benchmark_data["Close"],
            errors="coerce"
        )

        benchmark_data = benchmark_data.dropna(
            subset=["Close"]
        ).copy()

        if "Date" in benchmark_data.columns:
            benchmark_data["Date"] = pd.to_datetime(
                benchmark_data["Date"],
                errors="coerce"
            )

            benchmark_data = (
                benchmark_data
                .sort_values("Date")
                .reset_index(drop=True)
            )

        benchmark_data["Return"] = (
            benchmark_data["Close"].pct_change()
        )

        benchmark_data = benchmark_data.replace(
            [np.inf, -np.inf],
            np.nan
        )

        benchmark_data = benchmark_data.dropna(
            subset=["Return"]
        ).copy()



# ============================================================
# SELECT PORTFOLIO ANALYSIS PERIOD
# ============================================================

latest_date = portfolio_returns["Date"].max()


if analysis_period == "5 Years":

    start_date = latest_date - pd.DateOffset(
        years=5
    )

elif analysis_period == "10 Years":

    start_date = latest_date - pd.DateOffset(
        years=10
    )

elif analysis_period == "15 Years":

    start_date = latest_date - pd.DateOffset(
        years=15
    )

else:

    start_date = portfolio_returns["Date"].min()


analysis_data = portfolio_returns[
    portfolio_returns["Date"] >= start_date
].copy()


analysis_returns = analysis_data[
    "Portfolio Return"
].dropna().copy()


# ============================================================
# ALIGN PORTFOLIO AND BENCHMARK RETURNS
# ============================================================

benchmark_comparison = pd.DataFrame()


if not benchmark_data.empty:

    portfolio_returns_df = analysis_data[
        ["Date", "Portfolio Return"]
    ].copy()

    benchmark_returns_df = benchmark_data[
        ["Date", "Return"]
    ].copy()

    benchmark_returns_df = benchmark_returns_df.rename(
        columns={
            "Return": "Benchmark Return"
        }
    )

    benchmark_comparison = portfolio_returns_df.merge(
        benchmark_returns_df,
        on="Date",
        how="inner"
    )

    benchmark_comparison = benchmark_comparison.dropna(
        subset=[
            "Portfolio Return",
            "Benchmark Return"
        ]
    ).copy()

# ============================================================
# BENCHMARK COMPARISON METRICS
# ============================================================

# ============================================================
# BENCHMARK COMPARISON METRICS
# ============================================================

portfolio_total_return = np.nan
benchmark_total_return = np.nan
correlation = np.nan
beta = np.nan
hedge_ratio = np.nan
hedge_amount = np.nan

if analysis_mode == "Portfolio" and not benchmark_comparison.empty:

    portfolio_total_return = (
        (1 + benchmark_comparison["Portfolio Return"]).prod() - 1
    )

    benchmark_total_return = (
        (1 + benchmark_comparison["Benchmark Return"]).prod() - 1
    )

    correlation = benchmark_comparison[
        ["Portfolio Return", "Benchmark Return"]
    ].corr().iloc[0, 1]

    benchmark_variance = benchmark_comparison[
        "Benchmark Return"
    ].var()

    if benchmark_variance > 0:
        beta = (
            benchmark_comparison["Portfolio Return"]
            .cov(
                benchmark_comparison["Benchmark Return"]
            )
            / benchmark_variance
        )
   
    # Minimum-variance hedge ratio
    hedge_ratio = beta

    # Benchmark notional required for the hedge
    hedge_amount = abs(
        hedge_ratio * portfolio_value
    )

if len(analysis_returns) < backtest_window + 50:


    st.error(
        "The selected analysis period does not contain enough "
        "observations for the selected backtesting window."
    )


    st.stop()




# ============================================================
# BASIC STATISTICS
# ============================================================


daily_mean = analysis_returns.mean()


daily_volatility = analysis_returns.std()


annualized_volatility = (
    daily_volatility *
    np.sqrt(TRADING_DAYS)
)


worst_daily_return = analysis_returns.min()


best_daily_return = analysis_returns.max()




# ============================================================
# HISTORICAL VaR
# ============================================================


historical_95_return = np.percentile(
    analysis_returns,
    5
)


historical_99_return = np.percentile(
    analysis_returns,
    1
)




historical_95_loss = max(
    0,
    -historical_95_return *
    portfolio_value
)




historical_99_loss = max(
    0,
    -historical_99_return *
    portfolio_value
)




# ============================================================
# PARAMETRIC VaR
# ============================================================


parametric_95_return = (
    daily_mean +
    Z_95 *
    daily_volatility
)


parametric_99_return = (
    daily_mean +
    Z_99 *
    daily_volatility
)




parametric_95_loss = max(
    0,
    -parametric_95_return *
    portfolio_value
)




parametric_99_loss = max(
    0,
    -parametric_99_return *
    portfolio_value
)




# ============================================================
# MONTE CARLO SIMULATION
# ============================================================


np.random.seed(42)


simulated_returns = np.random.normal(
    loc=daily_mean,
    scale=daily_volatility,
    size=simulation_count
)




monte_carlo_95_return = np.percentile(
    simulated_returns,
    5
)


monte_carlo_99_return = np.percentile(
    simulated_returns,
    1
)




monte_carlo_95_loss = max(
    0,
    -monte_carlo_95_return *
    portfolio_value
)




monte_carlo_99_loss = max(
    0,
    -monte_carlo_99_return *
    portfolio_value
)




# ============================================================
# VaR COMPARISON
# ============================================================


var_comparison = pd.DataFrame(
    {
        "Method": [
            "Historical",
            "Parametric",
            "Monte Carlo"
        ],


        "95% VaR": [
            historical_95_loss,
            parametric_95_loss,
            monte_carlo_95_loss
        ],


        "99% VaR": [
            historical_99_loss,
            parametric_99_loss,
            monte_carlo_99_loss
        ]
    }
)




# ============================================================
# SELECTED VaR
# ============================================================


if confidence_level == "95%":


    selected_historical_var = historical_95_loss
    selected_parametric_var = parametric_95_loss
    selected_monte_carlo_var = monte_carlo_95_loss


    selected_historical_return = historical_95_return
    selected_monte_carlo_return = monte_carlo_95_return


else:


    selected_historical_var = historical_99_loss
    selected_parametric_var = parametric_99_loss
    selected_monte_carlo_var = monte_carlo_99_loss


    selected_historical_return = historical_99_return
    selected_monte_carlo_return = monte_carlo_99_return




# ============================================================
# STRESS TESTING
# ============================================================


stress_scenarios = {
    f"{selected_stress_scenario} ({selected_stress_shock:.1f}%)":
        selected_stress_shock / 100
}




stress_data = []


for scenario, market_return in stress_scenarios.items():


    portfolio_shock = market_return

    if pd.notna(beta):
     portfolio_shock = market_return * beta

    loss = abs(
    portfolio_shock *
    portfolio_value
   )


    remaining_value = (
        portfolio_value -
        loss
    )


    stress_data.append(
        {
            "Scenario": scenario,
            "Market Return": market_return,
            "Portfolio Loss": loss,
            "Remaining Value": remaining_value
        }
    )




stress_df = pd.DataFrame(
    stress_data
)




# ============================================================
# HISTORICAL WORST DAY
# ============================================================


worst_day_loss = abs(
    worst_daily_return *
    portfolio_value
)


worst_day_remaining = (
    portfolio_value -
    worst_day_loss
)




# ============================================================
# VaR BACKTESTING
# ============================================================


rolling_var_95 = (
    analysis_returns
    .rolling(backtest_window)
    .quantile(1 - CONFIDENCE_95)
    .shift(1)
)




rolling_var_99 = (
    analysis_returns
    .rolling(backtest_window)
    .quantile(1 - CONFIDENCE_99)
    .shift(1)
)




backtest_df = pd.DataFrame(
    {
        "Return": analysis_returns,
        "VaR_95": rolling_var_95,
        "VaR_99": rolling_var_99
    }
)




# Add actual dates while preserving index alignment


if has_date:


    date_series = analysis_data[
        "Date"
    ].reindex(
        backtest_df.index
    )


    backtest_df["Date"] = date_series.values


else:


    backtest_df["Date"] = np.arange(
        len(backtest_df)
    )




backtest_df = backtest_df.dropna(
    subset=[
        "VaR_95",
        "VaR_99"
    ]
).copy()




# ============================================================
# BREACH CALCULATION
# ============================================================


backtest_df["Breach_95"] = (
    backtest_df["Return"] <
    backtest_df["VaR_95"]
)




backtest_df["Breach_99"] = (
    backtest_df["Return"] <
    backtest_df["VaR_99"]
)




breaches_95 = int(
    backtest_df["Breach_95"].sum()
)


breaches_99 = int(
    backtest_df["Breach_99"].sum()
)




observations = len(
    backtest_df
)




actual_breach_rate_95 = (
    breaches_95 / observations
    if observations > 0
    else 0
)




actual_breach_rate_99 = (
    breaches_99 / observations
    if observations > 0
    else 0
)



expected_breach_rate_95 = 1 - CONFIDENCE_95
expected_breach_rate_99 = 1 - CONFIDENCE_99



# ============================================================
# KUPIEC POF TEST
# ============================================================


def kupiec_pof(
    breaches,
    observations,
    alpha
):


    if observations <= 0:


        return np.nan, np.nan


    x = breaches
    n = observations


    actual_rate = x / n


    eps = 1e-12


    p = np.clip(
        alpha,
        eps,
        1 - eps
    )


    phat = np.clip(
        actual_rate,
        eps,
        1 - eps
    )


    log_likelihood_null = (
        (n - x) * np.log(1 - p)
        +
        x * np.log(p)
    )


    log_likelihood_alt = (
        (n - x) * np.log(1 - phat)
        +
        x * np.log(phat)
    )


    lr_stat = (
        -2 *
        (
            log_likelihood_null
            -
            log_likelihood_alt
        )
    )


    p_value = 1 - chi2.cdf(
        lr_stat,
        df=1
    )


    return lr_stat, p_value




kupiec_lr_95, kupiec_p_95 = kupiec_pof(
    breaches_95,
    observations,
    0.05
)




kupiec_lr_99, kupiec_p_99 = kupiec_pof(
    breaches_99,
    observations,
    0.01
)

# ============================================================
# KUPIEC TEST RESULTS
# ============================================================

if pd.isna(kupiec_p_95):
    kupiec_result_95 = "Insufficient Data"
elif kupiec_p_95 >= 0.05:
    kupiec_result_95 = "PASS"
else:
    kupiec_result_95 = "FAIL"


if pd.isna(kupiec_p_99):
    kupiec_result_99 = "Insufficient Data"
elif kupiec_p_99 >= 0.05:
    kupiec_result_99 = "PASS"
else:
    kupiec_result_99 = "FAIL"

# ============================================================
# CHRISTOFFERSEN INDEPENDENCE TEST
# ============================================================


def christoffersen_independence(
    breach_series
):


    """
    Christoffersen Independence Test.


    Tests whether VaR breaches occur independently
    rather than clustering together.


    States:
        0 = No breach
        1 = Breach


    Transition counts:
        N00 = 0 -> 0
        N01 = 0 -> 1
        N10 = 1 -> 0
        N11 = 1 -> 1
    """


    breaches = np.asarray(
        breach_series,
        dtype=int
    )


    if len(breaches) < 2:


        return np.nan, np.nan


    n00 = 0
    n01 = 0
    n10 = 0
    n11 = 0


    for previous, current in zip(
        breaches[:-1],
        breaches[1:]
    ):


        if previous == 0 and current == 0:
            n00 += 1


        elif previous == 0 and current == 1:
            n01 += 1


        elif previous == 1 and current == 0:
            n10 += 1


        elif previous == 1 and current == 1:
            n11 += 1


    # Probability of a breach following a non-breach
    denominator_01 = n00 + n01


    if denominator_01 > 0:


        pi01 = n01 / denominator_01


    else:


        pi01 = 0.0




    # Probability of a breach following a breach
    denominator_11 = n10 + n11


    if denominator_11 > 0:


        pi11 = n11 / denominator_11


    else:


        pi11 = 0.0




    # Unconditional probability
    total_transitions = (
        n00 +
        n01 +
        n10 +
        n11
    )


    total_breaches = (
        n01 +
        n11
    )


    if total_transitions > 0:


        pi = (
            total_breaches /
            total_transitions
        )


    else:


        return np.nan, np.nan




    eps = 1e-12


    pi01 = np.clip(
        pi01,
        eps,
        1 - eps
    )


    pi11 = np.clip(
        pi11,
        eps,
        1 - eps
    )


    pi = np.clip(
        pi,
        eps,
        1 - eps
    )




    # Likelihood under independence
    log_likelihood_independence = (
        (n00 + n10) *
        np.log(1 - pi)
        +
        (n01 + n11) *
        np.log(pi)
    )




    # Likelihood under Markov dependence
    log_likelihood_markov = (
        n00 *
        np.log(1 - pi01)
        +
        n01 *
        np.log(pi01)
        +
        n10 *
        np.log(1 - pi11)
        +
        n11 *
        np.log(pi11)
    )




    lr_independence = (
        -2 *
        (
            log_likelihood_independence
            -
            log_likelihood_markov
        )
    )




    # Numerical protection
    lr_independence = max(
        0,
        lr_independence
    )




    p_value = 1 - chi2.cdf(
        lr_independence,
        df=1
    )




    return (
        lr_independence,
        p_value
    )




christoffersen_lr_95, christoffersen_p_95 = (
    christoffersen_independence(
        backtest_df["Breach_95"]
    )
)




christoffersen_lr_99, christoffersen_p_99 = (
    christoffersen_independence(
        backtest_df["Breach_99"]
    )
)




# ============================================================
# CHRISTOFFERSEN RESULT
# ============================================================


def test_result(
    p_value
):


    if pd.isna(p_value):


        return "Insufficient Data"


    if p_value >= 0.05:


        return "PASS"


    return "FAIL"




christoffersen_result_95 = test_result(
    christoffersen_p_95
)


christoffersen_result_99 = test_result(
    christoffersen_p_99
)




# ============================================================
# CONDITIONAL COVERAGE TEST
# ============================================================


conditional_coverage_lr_95 = (
    kupiec_lr_95 +
    christoffersen_lr_95
)


conditional_coverage_lr_99 = (
    kupiec_lr_99 +
    christoffersen_lr_99
)




conditional_coverage_p_95 = (
    1 -
    chi2.cdf(
        conditional_coverage_lr_95,
        df=2
    )
    if pd.notna(
        conditional_coverage_lr_95
    )
    else np.nan
)




conditional_coverage_p_99 = (
    1 -
    chi2.cdf(
        conditional_coverage_lr_99,
        df=2
    )
    if pd.notna(
        conditional_coverage_lr_99
    )
    else np.nan
)




conditional_coverage_result_95 = test_result(
    conditional_coverage_p_95
)


conditional_coverage_result_99 = test_result(
    conditional_coverage_p_99
)




# ============================================================
# BACKTEST SUMMARY
# ============================================================


backtest_summary = pd.DataFrame(
    {


        "Confidence Level": [
            "95%",
            "99%"
        ],


        "Expected Breach Rate": [
            expected_breach_rate_95,
            expected_breach_rate_99
        ],


        "Actual Breach Rate": [
            actual_breach_rate_95,
            actual_breach_rate_99
        ],


        "Number of Breaches": [
            breaches_95,
            breaches_99
        ],


        "Observations": [
            observations,
            observations
        ],


        "Kupiec LR": [
            kupiec_lr_95,
            kupiec_lr_99
        ],


        "Kupiec P-Value": [
            kupiec_p_95,
            kupiec_p_99
        ],


        "Kupiec Result": [
            test_result(kupiec_p_95),
            test_result(kupiec_p_99)
        ],


        "Christoffersen LR": [
            christoffersen_lr_95,
            christoffersen_lr_99
        ],


        "Christoffersen P-Value": [
            christoffersen_p_95,
            christoffersen_p_99
        ],


        "Christoffersen Result": [
            christoffersen_result_95,
            christoffersen_result_99
        ],


        "Conditional Coverage LR": [
            conditional_coverage_lr_95,
            conditional_coverage_lr_99
        ],


        "Conditional Coverage P-Value": [
            conditional_coverage_p_95,
            conditional_coverage_p_99
        ],


        "Conditional Coverage Result": [
            conditional_coverage_result_95,
            conditional_coverage_result_99
        ]
    }
)




# ============================================================
# HEADER
# ============================================================


st.title(
    "📊 Portfolio Risk Analytics & VaR Dashboard"
)




st.markdown(
    """
    **"Quantitative portfolio risk analysis using Historical, Parametric and Monte Carlo VaR, volatility analytics, backtesting, stress testing and benchmark performance analysis."**
    """
)




# ============================================================
# TABS
# ============================================================


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Overview",
        "📈 VaR Models",
        "🧪 VaR Backtesting",
        "⚠️ Stress Testing",
        "📉 Market Data"
    ]
)




# ============================================================
# TAB 1 — OVERVIEW
# ============================================================


with tab1:


    st.header(
        "Risk Dashboard"
    )




    col1, col2, col3, col4 = st.columns(4)




    with col1:


        st.metric(
            "Analysis Period",
            analysis_period
        )




    with col2:


        st.metric(
            "Observations",
            f"{len(analysis_data):,}"
        )




    with col3:


        st.metric(
            "Return Observations",
            f"{len(analysis_returns):,}"
        )




    with col4:

     trading_days_per_year = (
        analysis_data["Date"].dt.year
        .value_counts()
        .mean()
    )

    st.metric(
        "Trading Days / Year",
        f"{trading_days_per_year:.0f}"
    )




    if not benchmark_comparison.empty:
     st.subheader(f"Portfolio vs {benchmark}")

    cols = st.columns(4)

    cols[0].metric(
        "Portfolio Return",
        f"{portfolio_total_return * 100:.2f}%"
    )

    cols[1].metric(
        f"{benchmark} Return",
        f"{benchmark_total_return * 100:.2f}%"
    )

    cols[2].metric(
        "Beta",
        f"{beta:.2f}"
    )

    cols[3].metric(
        "Correlation",
        f"{correlation:.2f}"
    )

    hedge_col1, hedge_col2 = st.columns(2)

    hedge_col1.metric(
        "Optimal Hedge Ratio",
        f"{hedge_ratio:.2f}"
    )

    hedge_col2.metric(
        "Hedge Amount",
        f"₹{hedge_amount:,.0f}"
    )


    col1, col2, col3, col4 = st.columns(4)




    with col1:


        st.metric(
            "Portfolio Value",
            f"₹{portfolio_value:,.0f}"
        )




    with col2:


        st.metric(
            "Daily Volatility",
            f"{daily_volatility * 100:.2f}%"
        )




    with col3:


        st.metric(
            "Annualized Volatility",
            f"{annualized_volatility * 100:.2f}%"
        )




    with col4:


        st.metric(
            "Worst Daily Return",
            f"{worst_daily_return * 100:.2f}%"
        )




    st.divider()




    st.subheader(
        f"Selected {confidence_level} Risk"
    )




    col1, col2, col3 = st.columns(3)




    with col1:


        st.metric(
            "Historical VaR",
            f"₹{selected_historical_var:,.2f}"
        )




    with col2:


        st.metric(
            "Parametric VaR",
            f"₹{selected_parametric_var:,.2f}"
        )




    with col3:


        st.metric(
            "Monte Carlo VaR",
            f"₹{selected_monte_carlo_var:,.2f}"
        )




    st.divider()




    st.subheader(
        "VaR Backtesting Summary"
    )




    col1, col2, col3, col4 = st.columns(4)




    with col1:


        st.metric(
            "95% Expected Breaches",
            f"{observations * 0.05:.0f}"
        )




    with col2:


        st.metric(
            "95% Actual Breaches",
            f"{breaches_95}"
        )




    with col3:


        st.metric(
            "99% Expected Breaches",
            f"{observations * 0.01:.0f}"
        )




    with col4:


        st.metric(
            "99% Actual Breaches",
            f"{breaches_99}"
        )




    st.info(
        f"""
        **Primary confidence level:** {confidence_level}


        **Historical {confidence_level} VaR:**
        ₹{selected_historical_var:,.2f}


        **Historical worst-day loss:**
        ₹{worst_day_loss:,.2f}
        """
    )




# ============================================================
# TAB 2 — VaR MODELS
# ============================================================


with tab2:


    st.header(
        "Value at Risk — Model Comparison"
    )




    st.markdown(
        """
        VaR estimates the potential one-day portfolio loss
        under different statistical approaches.
        """
    )




    display_var = var_comparison.copy()




    display_var["95% VaR"] = (
        display_var["95% VaR"]
        .map(lambda x: f"₹{x:,.2f}")
    )




    display_var["99% VaR"] = (
        display_var["99% VaR"]
        .map(lambda x: f"₹{x:,.2f}")
    )




    st.dataframe(
        display_var,
        width="stretch",
        hide_index=True
    )




    st.divider()




    col1, col2, col3 = st.columns(3)




    with col1:


        st.subheader(
            "Historical VaR"
        )


        st.metric(
            "95% VaR",
            f"₹{historical_95_loss:,.2f}"
        )


        st.metric(
            "99% VaR",
            f"₹{historical_99_loss:,.2f}"
        )




    with col2:


        st.subheader(
            "Parametric VaR"
        )


        st.metric(
            "95% VaR",
            f"₹{parametric_95_loss:,.2f}"
        )


        st.metric(
            "99% VaR",
            f"₹{parametric_99_loss:,.2f}"
        )




    with col3:


        st.subheader(
            "Monte Carlo VaR"
        )


        st.metric(
            "95% VaR",
            f"₹{monte_carlo_95_loss:,.2f}"
        )


        st.metric(
            "99% VaR",
            f"₹{monte_carlo_99_loss:,.2f}"
        )




    st.divider()




    st.subheader(
        "VaR Model Comparison"
    )




    fig_var, ax_var = plt.subplots(
        figsize=(10, 5)
    )




    x = np.arange(
        len(var_comparison)
    )


    width = 0.35




    ax_var.bar(
        x - width / 2,
        var_comparison["95% VaR"],
        width,
        label="95% VaR"
    )




    ax_var.bar(
        x + width / 2,
        var_comparison["99% VaR"],
        width,
        label="99% VaR"
    )




    ax_var.set_title(
        "Portfolio VaR Model Comparison"
    )


    ax_var.set_ylabel(
        "Potential 1-Day Loss (₹)"
    )


    ax_var.set_xticks(x)


    ax_var.set_xticklabels(
        var_comparison["Method"]
    )


    ax_var.legend()


    ax_var.grid(
        axis="y",
        alpha=0.3
    )




    fig_var.tight_layout()




    st.pyplot(
        fig_var,
        width="stretch"
    )




    st.divider()




    st.subheader(
        "Historical Return Distribution"
    )




    fig_hist, ax_hist = plt.subplots(
        figsize=(10, 5)
    )




    ax_hist.hist(
        analysis_returns * 100,
        bins=50,
        edgecolor="black"
    )




    ax_hist.axvline(
        historical_95_return * 100,
        linestyle="--",
        linewidth=2,
        label="95% Historical VaR"
    )




    ax_hist.axvline(
        historical_99_return * 100,
        linestyle="--",
        linewidth=2,
        label="99% Historical VaR"
    )




    ax_hist.set_title(
        "Portfolio 50 Daily Return Distribution"
    )


    ax_hist.set_xlabel(
        "Daily Return (%)"
    )


    ax_hist.set_ylabel(
        "Frequency"
    )


    ax_hist.legend()


    ax_hist.grid(
        axis="y",
        alpha=0.3
    )




    fig_hist.tight_layout()




    st.pyplot(
        fig_hist,
        width="stretch"
    )




    st.divider()




    st.subheader(
        "Monte Carlo Simulation"
    )




    st.write(
        f"""
        The simulation generates **{simulation_count:,}**
        possible one-day returns using the historical mean
        and volatility of the selected portfolio..
        """
    )




    fig_mc, ax_mc = plt.subplots(
        figsize=(10, 5)
    )




    ax_mc.hist(
        simulated_returns * 100,
        bins=60,
        edgecolor="black"
    )




    ax_mc.axvline(
        monte_carlo_95_return * 100,
        linestyle="--",
        linewidth=2,
        label="95% Monte Carlo VaR"
    )




    ax_mc.axvline(
        monte_carlo_99_return * 100,
        linestyle="--",
        linewidth=2,
        label="99% Monte Carlo VaR"
    )




    ax_mc.set_title(
        "Monte Carlo Simulated Return Distribution"
    )


    ax_mc.set_xlabel(
        "Simulated Daily Return (%)"
    )


    ax_mc.set_ylabel(
        "Frequency"
    )


    ax_mc.legend()


    ax_mc.grid(
        axis="y",
        alpha=0.3
    )




    fig_mc.tight_layout()




    st.pyplot(
        fig_mc,
        width="stretch"
    )




# ============================================================
# TAB 3 — VaR BACKTESTING
# ============================================================


with tab3:


    st.header(
        "🧪 VaR Backtesting"
    )




    st.markdown(
        f"""
        The backtest compares actual portfolio returns against
        rolling historical VaR calculated using the previous
        **{backtest_window} observations**.


        A **VaR breach** occurs when the actual return is worse
        than the estimated VaR threshold.
        """
    )




    # --------------------------------------------------------
    # DYNAMIC BACKTEST INFORMATION
    # --------------------------------------------------------


    info_col1, info_col2, info_col3 = st.columns(3)




    with info_col1:


        st.metric(
            "Backtesting Window",
            f"{backtest_window} days"
        )




    with info_col2:


        st.metric(
            "Backtest Observations",
            f"{observations:,}"
        )




    with info_col3:


        if has_date:


            first_backtest_date = (
                backtest_df["Date"].min()
            )


            last_backtest_date = (
                backtest_df["Date"].max()
            )


            st.metric(
                "Backtest Period",
                f"{first_backtest_date.strftime('%Y-%m-%d')} → "
                f"{last_backtest_date.strftime('%Y-%m-%d')}"
            )


        else:


            st.metric(
                "Backtest Period",
                "Observation Based"
            )




    st.divider()




    # --------------------------------------------------------
    # BACKTEST METRICS
    # --------------------------------------------------------


    st.subheader(
        "Backtest Results"
    )




    col1, col2, col3, col4 = st.columns(4)




    with col1:


        st.metric(
            "95% Expected",
            f"{observations * 0.05:.0f}"
        )




    with col2:


        st.metric(
            "95% Actual",
            f"{breaches_95}"
        )




    with col3:


        st.metric(
            "99% Expected",
            f"{observations * 0.01:.0f}"
        )




    with col4:


        st.metric(
            "99% Actual",
            f"{breaches_99}"
        )




    # --------------------------------------------------------
    # BACKTEST TABLE
    # --------------------------------------------------------


    st.subheader(
        "Breach Statistics"
    )




    display_backtest = backtest_summary.copy()




    display_backtest[
        "Expected Breach Rate"
    ] = (
        display_backtest[
            "Expected Breach Rate"
        ] * 100
    ).map(
        lambda x: f"{x:.2f}%"
    )




    display_backtest[
        "Actual Breach Rate"
    ] = (
        display_backtest[
            "Actual Breach Rate"
        ] * 100
    ).map(
        lambda x: f"{x:.2f}%"
    )




    for column in [
        "Kupiec LR",
        "Kupiec P-Value",
        "Christoffersen LR",
        "Christoffersen P-Value",
        "Conditional Coverage LR",
        "Conditional Coverage P-Value"
    ]:


        display_backtest[column] = (
            display_backtest[column]
            .map(
                lambda x:
                f"{x:.4f}"
                if pd.notna(x)
                else "N/A"
            )
        )




    st.dataframe(
        display_backtest,
        width="stretch",
        hide_index=True
    )




    st.divider()




    # --------------------------------------------------------
    # KUPIEC
    # --------------------------------------------------------


    st.subheader(
        "Kupiec Proportion of Failures (POF)"
    )




    st.markdown(
        """
        The Kupiec POF test checks whether the observed number
        of VaR breaches is statistically consistent with the
        expected breach probability.


        **Null hypothesis:** the VaR model has the correct
        unconditional coverage.


        **Decision rule:** P-value ≥ 0.05 → PASS
        """
    )




    col1, col2 = st.columns(2)




    with col1:


        st.metric(
            "95% Kupiec P-Value",
            f"{kupiec_p_95:.4f}"
        )


        if kupiec_result_95 == "PASS":


            st.success(
                "95% VaR Kupiec Test: PASS"
            )


        else:


            st.error(
                "95% VaR Kupiec Test: FAIL"
            )




    with col2:


        st.metric(
            "99% Kupiec P-Value",
            f"{kupiec_p_99:.4f}"
        )


        if kupiec_result_99 == "PASS":


            st.success(
                "99% VaR Kupiec Test: PASS"
            )


        else:


            st.error(
                "99% VaR Kupiec Test: FAIL"
            )




    st.divider()




    # --------------------------------------------------------
    # CHRISTOFFERSEN
    # --------------------------------------------------------


    st.subheader(
        "Christoffersen Independence Test"
    )




    st.markdown(
        """
        The Christoffersen Independence Test checks whether
        VaR breaches occur independently over time.


        A model can have the correct total number of breaches
        but still be poor if breaches cluster during volatile
        periods.


        **Null hypothesis:** VaR breaches are independent.


        **Decision rule:** P-value ≥ 0.05 → PASS
        """
    )




    col1, col2 = st.columns(2)




    with col1:


        st.metric(
            "95% Christoffersen P-Value",
            f"{christoffersen_p_95:.4f}"
            if pd.notna(christoffersen_p_95)
            else "N/A"
        )


        st.metric(
            "95% Independence LR",
            f"{christoffersen_lr_95:.4f}"
            if pd.notna(christoffersen_lr_95)
            else "N/A"
        )




        if christoffersen_result_95 == "PASS":


            st.success(
                "95% Christoffersen Test: PASS"
            )


        else:


            st.error(
                "95% Christoffersen Test: FAIL"
            )




    with col2:


        st.metric(
            "99% Christoffersen P-Value",
            f"{christoffersen_p_99:.4f}"
            if pd.notna(christoffersen_p_99)
            else "N/A"
        )


        st.metric(
            "99% Independence LR",
            f"{christoffersen_lr_99:.4f}"
            if pd.notna(christoffersen_lr_99)
            else "N/A"
        )




        if christoffersen_result_99 == "PASS":


            st.success(
                "99% Christoffersen Test: PASS"
            )


        else:


            st.error(
                "99% Christoffersen Test: FAIL"
            )




    st.divider()




    # --------------------------------------------------------
    # CONDITIONAL COVERAGE
    # --------------------------------------------------------


    st.subheader(
        "Conditional Coverage Test"
    )




    st.markdown(
        """
        The Conditional Coverage Test combines the Kupiec POF
        test and the Christoffersen Independence Test.


        It checks both:


        • Whether the number of breaches is correct.


        • Whether breaches occur independently.


        **Null hypothesis:** the VaR model has correct coverage
        and independent breaches.


        **Decision rule:** P-value ≥ 0.05 → PASS
        """
    )




    col1, col2 = st.columns(2)




    with col1:


        st.metric(
            "95% Conditional Coverage LR",
            f"{conditional_coverage_lr_95:.4f}"
        )


        st.metric(
            "95% Conditional Coverage P-Value",
            f"{conditional_coverage_p_95:.4f}"
        )




        if conditional_coverage_result_95 == "PASS":


            st.success(
                "95% Conditional Coverage: PASS"
            )


        else:


            st.error(
                "95% Conditional Coverage: FAIL"
            )




    with col2:


        st.metric(
            "99% Conditional Coverage LR",
            f"{conditional_coverage_lr_99:.4f}"
        )


        st.metric(
            "99% Conditional Coverage P-Value",
            f"{conditional_coverage_p_99:.4f}"
        )




        if conditional_coverage_result_99 == "PASS":


            st.success(
                "99% Conditional Coverage: PASS"
            )


        else:


            st.error(
                "99% Conditional Coverage: FAIL"
            )




    st.divider()




    # --------------------------------------------------------
    # 95% BACKTEST CHART
    # --------------------------------------------------------


    st.subheader(
        "95% Historical VaR Backtesting"
    )




    fig_bt95, ax_bt95 = plt.subplots(
        figsize=(12, 5)
    )




    ax_bt95.plot(
        backtest_df["Date"],
        backtest_df["Return"] * 100,
        label="Actual Return",
        linewidth=1
    )




    ax_bt95.plot(
        backtest_df["Date"],
        backtest_df["VaR_95"] * 100,
        linestyle="--",
        linewidth=2,
        label="Rolling 95% VaR"
    )




    breach_points_95 = backtest_df[
        backtest_df["Breach_95"]
    ]




    ax_bt95.scatter(
        breach_points_95["Date"],
        breach_points_95["Return"] * 100,
        marker="x",
        s=40,
        label="VaR Breach"
    )




    ax_bt95.set_title(
        "Actual Returns vs Rolling 95% Historical VaR"
    )




    ax_bt95.set_ylabel(
        "Return / VaR (%)"
    )




    ax_bt95.set_xlabel(
        "Date"
    )




    ax_bt95.legend()


    ax_bt95.grid(
        alpha=0.3
    )




    fig_bt95.autofmt_xdate()


    fig_bt95.tight_layout()




    st.pyplot(
        fig_bt95,
        width="stretch"
    )




    # --------------------------------------------------------
    # 99% BACKTEST CHART
    # --------------------------------------------------------


    st.subheader(
        "99% Historical VaR Backtesting"
    )




    fig_bt99, ax_bt99 = plt.subplots(
        figsize=(12, 5)
    )




    ax_bt99.plot(
        backtest_df["Date"],
        backtest_df["Return"] * 100,
        label="Actual Return",
        linewidth=1
    )




    ax_bt99.plot(
        backtest_df["Date"],
        backtest_df["VaR_99"] * 100,
        linestyle="--",
        linewidth=2,
        label="Rolling 99% VaR"
    )




    breach_points_99 = backtest_df[
        backtest_df["Breach_99"]
    ]




    ax_bt99.scatter(
        breach_points_99["Date"],
        breach_points_99["Return"] * 100,
        marker="x",
        s=40,
        label="VaR Breach"
    )




    ax_bt99.set_title(
        "Actual Returns vs Rolling 99% Historical VaR"
    )




    ax_bt99.set_ylabel(
        "Return / VaR (%)"
    )




    ax_bt99.set_xlabel(
        "Date"
    )




    ax_bt99.legend()


    ax_bt99.grid(
        alpha=0.3
    )




    fig_bt99.autofmt_xdate()


    fig_bt99.tight_layout()




    st.pyplot(
        fig_bt99,
        width="stretch"
    )




# ============================================================
# TAB 4 — STRESS TESTING
# ============================================================


with tab4:


    st.header(
        "⚠️ Portfolio Stress Testing"
    )




    st.write(
        f"""
        Stress testing estimates the impact of predefined
        market shocks on a **₹{portfolio_value:,.0f} portfolio**.
        """
    )




    display_stress = stress_df.copy()




    display_stress[
        "Market Return"
    ] = (
        display_stress[
            "Market Return"
        ] * 100
    ).map(
        lambda x: f"{x:.0f}%"
    )




    display_stress[
        "Portfolio Loss"
    ] = (
        display_stress[
            "Portfolio Loss"
        ].map(
            lambda x: f"₹{x:,.0f}"
        )
    )




    display_stress[
        "Remaining Value"
    ] = (
        display_stress[
            "Remaining Value"
        ].map(
            lambda x: f"₹{x:,.0f}"
        )
    )




    st.dataframe(
        display_stress,
        width="stretch",
        hide_index=True
    )




    st.divider()




    st.subheader(
        "Stress Scenario Losses"
    )




    fig_stress, ax_stress = plt.subplots(
        figsize=(10, 5)
    )




    stress_labels = stress_df[
    "Scenario"
].tolist()




    stress_values = stress_df[
        "Portfolio Loss"
    ].values




    bars = ax_stress.bar(
        stress_labels,
        stress_values
    )




    ax_stress.set_title(
        "Portfolio Loss Under Stress Scenarios"
    )




    ax_stress.set_ylabel(
        "Portfolio Loss (₹)"
    )




    ax_stress.grid(
        axis="y",
        alpha=0.3
    )




    for bar, value in zip(
        bars,
        stress_values
    ):


        ax_stress.text(
            bar.get_x() +
            bar.get_width() / 2,
            bar.get_height(),
            f"₹{value:,.0f}",
            ha="center",
            va="bottom"
        )




    fig_stress.tight_layout()




    st.pyplot(
        fig_stress,
        width="stretch"
    )




    st.divider()




    st.subheader(
        "Historical Worst-Day Stress"
    )




    col1, col2, col3 = st.columns(3)




    with col1:


        st.metric(
            "Worst Daily Return",
            f"{worst_daily_return * 100:.2f}%"
        )




    with col2:


        st.metric(
            "Portfolio Loss",
            f"₹{worst_day_loss:,.2f}"
        )




    with col3:


        st.metric(
            "Remaining Portfolio",
            f"₹{worst_day_remaining:,.2f}"
        )




    st.write(
        f"""
        The worst observed daily return in the selected
        analysis period was **{worst_daily_return * 100:.2f}%**.


        Applied to the selected portfolio, this movement would
        result in a loss of approximately
        **₹{worst_day_loss:,.2f}**.
        """
    )




# ============================================================
# TAB 5 — MARKET DATA
# ============================================================


with tab5:


    st.header(
        "📉 Nifty 50 Market Data"
    )




    col1, col2, col3, col4 = st.columns(4)




    with col1:


        st.metric(
            "First Date",
            (
                data["Date"].min().strftime("%d-%m-%Y")
                if has_date
                else "N/A"
            )
        )




    with col2:


        st.metric(
            "Last Date",
            (
                data["Date"].max().strftime("%d-%m-%Y")
                if has_date
                else "N/A"
            )
        )




    with col3:


        st.metric(
            "Total Observations",
            f"{len(data):,}"
        )




    with col4:


        st.metric(
            "Current Close",
            f"₹{data[price_column].iloc[-1]:,.2f}"
        )




    st.divider()




    st.subheader(
        "Nifty 50 Price History"
    )




    fig_price, ax_price = plt.subplots(
        figsize=(12, 5)
    )




    if has_date:


        ax_price.plot(
            data["Date"],
            data[price_column],
            linewidth=1.5
        )


        ax_price.set_xlabel(
            "Date"
        )


    else:


        ax_price.plot(
            data[price_column],
            linewidth=1.5
        )


        ax_price.set_xlabel(
            "Observation"
        )




    ax_price.set_title(
        "Nifty 50 Closing Price"
    )




    ax_price.set_ylabel(
        "Nifty 50 Level"
    )




    ax_price.grid(
        alpha=0.3
    )




    fig_price.autofmt_xdate()


    fig_price.tight_layout()




    st.pyplot(
        fig_price,
        width="stretch"
    )




    st.divider()




    st.subheader(
        "Recent Market Data"
    )




    display_columns = [
        column
        for column in [
            "Date",
            "Open",
            "High",
            "Low",
            "Close",
            "Volume",
            "Return"
        ]
        if column in data.columns
    ]




    recent_data = data[
        display_columns
    ].tail(
        20
    ).copy()




    if "Return" in recent_data.columns:


        recent_data["Return"] = (
            recent_data["Return"] * 100
        ).round(4)




    st.dataframe(
        recent_data,
        width="stretch",
        hide_index=True
    )




# ============================================================
# FINAL RISK INTERPRETATION
# ============================================================


st.divider()


st.header(
    "Risk Interpretation"
)




st.info(
    f"""
    **Portfolio Value:** ₹{portfolio_value:,.0f}


    **Analysis Period:** {analysis_period}


    **Primary Confidence Level:** {confidence_level}


    **Historical VaR:** ₹{selected_historical_var:,.2f}


    **Parametric VaR:** ₹{selected_parametric_var:,.2f}


    **Monte Carlo VaR:** ₹{selected_monte_carlo_var:,.2f}


    **Historical Worst-Day Loss:** ₹{worst_day_loss:,.2f}


    Historical VaR uses the observed return distribution.
    Parametric VaR assumes normally distributed returns.
    Monte Carlo VaR generates simulated return scenarios.


    VaR backtesting checks whether the model produces
    approximately the expected number of breaches.


    The Kupiec POF test evaluates unconditional coverage.


    The Christoffersen Independence Test evaluates whether
    VaR breaches occur independently rather than clustering.


    The Conditional Coverage Test combines both Kupiec and
    Christoffersen tests to evaluate overall VaR adequacy.
    """
)




# ============================================================
# FOOTER
# ============================================================


st.divider()


st.caption(
    "Nifty 50 Market Risk Analytics | Historical • Parametric • Monte Carlo VaR • Backtesting • Kupiec POF • Christoffersen • Conditional Coverage • Stress Testing"
)

