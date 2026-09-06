# 📊 Market Risk Analytics Engine

A comprehensive portfolio risk analytics system for measuring and evaluating market risk using multiple Value at Risk (VaR) methodologies and stress testing on Indian market data.

## 🎯 Overview

This project implements a professional-grade market risk analytics platform that analyzes the risk characteristics of a Nifty 50 portfolio (₹10 lakh). It employs multiple statistical and simulation-based approaches to quantify portfolio risk, validate models through backtesting, and assess resilience under extreme market scenarios.

### Key Capabilities

- **Multiple VaR Methodologies**: Historical, Parametric, and Monte Carlo simulation approaches
- **Risk Metrics**: Value at Risk (VaR), Expected Shortfall (ES), and volatility analysis
- **Model Validation**: Backtesting with Kupiec POF test to validate model accuracy
- **Stress Testing**: Analyze portfolio losses under hypothetical market shocks
- **Interactive Dashboard**: Streamlit-based UI for exploring risk metrics and visualizations
- **Market Data Integration**: Real-time data fetching and processing for Indian equities and indices

## ✨ Features

### Value at Risk (VaR) Calculations
- **Historical VaR**: Empirical percentile method based on historical returns
- **Parametric VaR**: Assumes normal distribution of returns
- **Monte Carlo VaR**: Simulation-based approach with 10,000 simulations

### Risk Analysis Tools
- **Volatility Analysis**: Calculate and annualize daily volatility
- **Expected Shortfall**: Measure average loss beyond VaR
- **VaR Comparison**: Compare results across methodologies
- **Backtesting**: Validate VaR models using Kupiec Proportion of Failures (POF) test

### Portfolio Scenarios
- **Stress Testing**: Test portfolio under -2%, -5%, -10%, and -20% market shocks
- **Historical Scenarios**: Analyze worst historical returns
- **Scenario Visualization**: Plot potential portfolio losses

### Interactive Dashboard
- Real-time risk metric calculations
- Multi-page interactive interface
- Dynamic asset selection and analysis
- Comprehensive visualizations with Plotly

## 🏗️ Project Structure

```
Market_risk_analytics/
├── dashboard/
│   └── app.py                          # Main Streamlit dashboard application
│
├── src/
│   ├── config.py                       # Central configuration (portfolio value, confidence levels)
│   ├── backtesting.py                  # VaR backtesting and Kupiec test implementation
│   ├── backtesting_plot.py             # Backtesting visualizations
│   ├── data_analysis.py                # Statistical analysis of market data
│   ├── data_collection.py              # Data fetching and preprocessing
│   ├── fetch_nifty_data.py             # Nifty 50 data acquisition
│   ├── historical_var.py               # Historical VaR calculations
│   ├── market_data.py                  # Market data utilities and validation
│   ├── market_selector.py              # Asset selection interface
│   ├── monte_carlo_var.py              # Monte Carlo simulation for VaR
│   ├── nse_universe.py                 # NSE equities and indices management
│   ├── parametric_var.py               # Parametric VaR calculations
│   ├── returns_calculation.py          # Daily and cumulative returns computation
│   ├── stress_testing.py               # Stress testing under market shocks
│   ├── stress_testing_plot.py          # Stress test visualizations
│   ├── var_comparison.py               # Compare VaR methodologies
│   └── volatility_analysis.py          # Volatility metrics and analysis
│
├── data/
│   ├── nifty_returns.csv               # Nifty 50 daily returns
│   ├── nifty50_data.csv                # Nifty 50 OHLCV data
│   ├── market_data/                    # Individual stock and index data
│   │   ├── Index__*.csv                # Indices (CNX100, CNXIT, CNXMETAL, CNXPHARMA, NSEBANK, NSEI)
│   │   └── Stock_*.csv                 # Individual stocks (20MICRONS, 3MINDIA, ABCAPITAL, INFY, etc.)
│   └── universe/
│       ├── nse_equities.csv            # NSE equity universe reference
│       └── nse_indices.csv             # NSE indices reference
│
├── docs/
│   ├── project_description.txt         # Project overview and objectives
│   └── risk_analysis_report.md         # Detailed risk analysis findings
│
├── results/                            # Output directory for analysis results
└── README.md                           # This file
```

## 🚀 Quick Start

### Prerequisites

- **Python**: 3.8 or higher
- **Operating System**: Windows, macOS, or Linux
- **Internet Connection**: Required for data fetching (optional, can use provided data files)

### Installation

1. **Clone or download the project**
   ```bash
   cd Market_risk_analytics
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   **Required packages:**
   - streamlit >= 1.28
   - pandas >= 1.5.0
   - numpy >= 1.23.0
   - scipy >= 1.9.0
   - plotly >= 5.0.0
   - yfinance >= 0.2.0

4. **Verify installation**
   ```bash
   python -c "import streamlit; print('Streamlit installed successfully')"
   ```

### Running the Dashboard

```bash
# From the project root directory
streamlit run dashboard/app.py
```

The dashboard will open in your default browser at `http://localhost:8501`

### Running Individual Analysis Scripts

```bash
# Calculate Historical VaR
python src/historical_var.py

# Calculate Parametric VaR
python src/parametric_var.py

# Run Monte Carlo simulation
python src/monte_carlo_var.py

# Perform VaR backtesting
python src/backtesting.py

# Conduct stress testing
python src/stress_testing.py

# Compare VaR methodologies
python src/var_comparison.py
```

## 📊 Core Analysis Modules

### 1. **VaR Calculations**

#### Historical VaR (`historical_var.py`)
- Empirical percentile method
- No distribution assumptions
- Uses historical Nifty 50 returns
- Calculates 95% and 99% confidence levels

#### Parametric VaR (`parametric_var.py`)
- Assumes normal distribution of returns
- Uses mean and volatility
- Faster computation than simulation methods
- Provides analytical confidence intervals

#### Monte Carlo VaR (`monte_carlo_var.py`)
- Simulation-based approach (10,000 simulations)
- Captures non-linear risk exposures
- Flexible for complex portfolios
- Computationally intensive but comprehensive

### 2. **Volatility Analysis** (`volatility_analysis.py`)

Calculates:
- Daily volatility from historical returns
- Annualized volatility (√252 factor)
- Rolling volatility windows
- Volatility term structure

### 3. **Returns Analysis** (`returns_calculation.py`)

Computes:
- Daily returns from OHLC data
- Cumulative returns over time
- Log returns for analysis
- Return statistics (mean, std, skewness, kurtosis)

### 4. **VaR Backtesting** (`backtesting.py`)

Validates model accuracy through:
- **Kupiec Proportion of Failures (POF) Test**: Tests if actual breach frequency matches expected frequency
- **Breach Counting**: Tracks exceptions to VaR estimates
- **Model Evaluation**: Determines if model passes statistical significance test
- **Confidence Intervals**: Computes expected breach ranges

### 5. **Stress Testing** (`stress_testing.py`)

Scenario analysis under:
- -2% market shock (minor correction)
- -5% market shock (moderate correction)
- -10% market shock (significant correction)
- -20% market shock (severe crash)

Measures:
- Absolute portfolio loss (₹)
- Percentage loss
- Worst-case scenarios

## 📈 Sample Results

### Portfolio Configuration
- **Portfolio Value**: ₹10,00,000
- **Underlying Asset**: Nifty 50
- **Risk Horizon**: 1 trading day
- **Annualized Volatility**: 18.09%

### VaR Results (95% Confidence Level)
| Methodology | Loss % | Loss (₹) |
|---|---|---|
| Historical | 1.52% | ₹15,200 |
| Parametric | 1.82% | ₹18,200 |
| Monte Carlo | 1.83% | ₹18,300 |

### VaR Results (99% Confidence Level)
| Methodology | Loss % | Loss (₹) |
|---|---|---|
| Historical | 3.16% | ₹31,600 |
| Parametric | 2.59% | ₹25,900 |
| Monte Carlo | 2.59% | ₹25,900 |

### Backtesting Results
- **Test Period**: 1,235 observations
- **Expected Breaches**: 62
- **Actual Breaches**: 55
- **Actual Breach Rate**: 4.45%
- **Kupiec p-value**: 0.3696 ✅ (Model passes test at 5% significance)

### Stress Testing
| Shock Scenario | Portfolio Loss |
|---|---|
| -2% | ₹20,000 |
| -5% | ₹50,000 |
| -10% | ₹1,00,000 |
| -20% | ₹2,00,000 |

## 🔄 Workflow

### Typical Analysis Flow

```
1. Data Collection
   └─→ fetch_nifty_data.py / market_data.py
   
2. Returns Calculation
   └─→ returns_calculation.py
   
3. Risk Analysis
   ├─→ volatility_analysis.py
   ├─→ historical_var.py
   ├─→ parametric_var.py
   └─→ monte_carlo_var.py
   
4. Model Validation
   └─→ backtesting.py
   
5. Scenario Analysis
   └─→ stress_testing.py
   
6. Visualization & Reporting
   ├─→ var_comparison.py
   ├─→ backtesting_plot.py
   ├─→ stress_testing_plot.py
   └─→ dashboard/app.py (Interactive)
```

## 🖥️ Dashboard Features

The Streamlit dashboard provides:

### Multi-Page Interface
- **Risk Overview**: Summary of all risk metrics
- **VaR Analysis**: Detailed VaR calculations and comparisons
- **Backtesting**: Model validation results and statistical tests
- **Stress Testing**: Scenario analysis and impact visualization
- **Market Data**: Asset search and price analysis

### Interactive Components
- Asset selection and search
- Date range filtering
- Confidence level adjustment
- Scenario customization
- Export capabilities

## 📥 Data Management

### Data Sources
- **NSE India**: Via yfinance integration
- **CSV Files**: Pre-downloaded historical data in `data/` folder

### Data Files
- `nifty_returns.csv`: Daily returns (pre-calculated)
- `nifty50_data.csv`: OHLCV data
- `market_data/`: Individual security data
- `universe/`: NSE equity and index reference data

### Data Processing
- Missing value handling
- Outlier detection
- Return calculations
- Volatility computation
- Normalization for analysis

## ⚙️ Configuration

Edit `src/config.py` to customize:

```python
# Portfolio Size
PORTFOLIO_VALUE = 10_000_000  # Modify portfolio value in ₹

# Confidence Levels
CONFIDENCE_LEVEL_95 = 0.95    # For VaR at 95% confidence
CONFIDENCE_LEVEL_99 = 0.99    # For VaR at 99% confidence

# Simulation Parameters
MONTE_CARLO_SIMULATIONS = 10_000  # Number of Monte Carlo paths
```

## 📚 Methodological Foundations

### Value at Risk (VaR)
VaR is the maximum potential loss that an investment portfolio may suffer during a given time period with a specified confidence level.

**Formula**: Loss = Portfolio Value × VaR %

### Expected Shortfall (Conditional VaR)
Average loss exceeding the VaR threshold; provides tail risk insights.

### Kupiec POF Test
Statistical test validating VaR model accuracy by comparing actual and expected exception frequencies.

### Volatility (Standard Deviation)
Measures the dispersion of returns; annualized for comparability.

### Monte Carlo Simulation
Generates random return scenarios based on historical statistics to estimate risk distributions.

## 🔍 Interpretation Guide

### Understanding VaR Results

**"95% VaR of 1.52% means:**
- There is a 95% probability that daily losses won't exceed 1.52%
- There is a 5% probability of losses exceeding 1.52%
- On a ₹10 lakh portfolio, this equals ₹15,200 maximum expected loss

### Choosing VaR Methodologies

| Method | Pros | Cons | Use Case |
|---|---|---|---|
| **Historical** | Simple, no assumptions | Requires long history, ignores recent regime changes | Baseline, regulatory compliance |
| **Parametric** | Fast, analytical | Assumes normality, poor for tail risks | Quick assessments, simple portfolios |
| **Monte Carlo** | Flexible, captures complexity | Computationally intensive, parameter-dependent | Complex portfolios, exotic instruments |

## 🧪 Testing & Validation

### Running Tests
```bash
# Verify data integrity
python src/data_analysis.py

# Validate VaR calculations
python src/var_comparison.py

# Check backtesting results
python src/backtesting.py
```

### Model Performance
- Backtesting validates 95% VaR accuracy
- Kupiec test confirms statistical validity
- Multi-method comparison ensures robustness

## 🚨 Limitations & Considerations

1. **Historical Data Bias**: Past performance may not predict future risk
2. **Normal Distribution Assumption**: Parametric method may underestimate tail risks
3. **Portfolio Simplification**: Analysis assumes single Nifty 50 position
4. **Market Regime Changes**: Volatility regimes may shift unexpectedly
5. **Liquidity Risk**: Assumes instantaneous position exits
6. **Concentration Risk**: Single index exposure lacks diversification

## 🔄 Updating Data

### Manual Update
```bash
# Update Nifty 50 data
python src/fetch_nifty_data.py

# Update market data
python src/data_collection.py
```

### Frequency Recommendations
- **Daily**: Update before market close
- **Weekly**: Reassess volatility and VaR
- **Monthly**: Validate models, run comprehensive analysis

## 📖 Documentation

- **Risk Analysis Report**: See [docs/risk_analysis_report.md](docs/risk_analysis_report.md)
- **Project Description**: See [docs/project_description.txt](docs/project_description.txt)
- **Code Comments**: Each module contains inline documentation

## 🤝 Contributing

To extend this project:

1. Add new risk metrics in `src/` directory
2. Create visualization modules using Plotly
3. Enhance dashboard pages
4. Improve data collection
5. Add new test cases
6. Update documentation

## 📝 License

This project is created for educational and analytical purposes.

## 📞 Support & Questions

For questions or issues:
1. Review the risk analysis report for methodology details
2. Check inline code comments in relevant modules
3. Consult the dashboard for interactive exploration
4. Refer to VaR literature for theoretical background

## 🎓 Learning Resources

### Key Concepts
- [Value at Risk (VaR) - Investopedia](https://www.investopedia.com/terms/v/var.asp)
- [Expected Shortfall - Wikipedia](https://en.wikipedia.org/wiki/Expected_shortfall)
- [Kupiec POF Test - Bank of International Settlements](https://www.bis.org/)

### Tools & Libraries
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Pandas User Guide](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [SciPy Statistics](https://docs.scipy.org/doc/scipy/reference/stats.html)

## 📊 Performance Metrics

| Metric | Value |
|---|---|
| Data Points Analyzed | 1,235 observations |
| Analysis Period | Multi-year historical data |
| Portfolio Volatility | ~18% annualized |
| Model Confidence | 95% & 99% levels |
| Backtesting Status | ✅ Passed Kupiec test |

---

**Last Updated**: 2026-08-30  
**Version**: 1.0  
**Status**: Production Ready
