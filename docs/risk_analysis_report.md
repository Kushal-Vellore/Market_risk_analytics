# Nifty 50 Market Risk Analysis

## 1. Project Overview

This project measures and evaluates the market risk of a ₹10 lakh Nifty 50 portfolio using multiple Value at Risk (VaR) methodologies.

The project includes:
- Historical VaR
- Parametric VaR
- Monte Carlo VaR
- VaR model comparison
- VaR backtesting
- Kupiec test
- Stress testing

## 2. Portfolio

Portfolio Value: ₹10,00,000

Underlying Asset: Nifty 50

Risk Horizon: 1 trading day

## 3. Volatility Analysis

Daily volatility was calculated from historical Nifty 50 returns.

Annualized volatility was approximately 18.09%.

## 4. VaR Results

### 95% VaR

Historical VaR: 1.52%  
Parametric VaR: 1.82%  
Monte Carlo VaR: 1.83%

### 99% VaR

Historical VaR: 3.16%  
Parametric VaR: 2.59%  
Monte Carlo VaR: 2.59%

For a ₹10 lakh portfolio, these represent the estimated potential losses at the respective confidence levels.

## 5. VaR Backtesting

The 95% VaR model was backtested over 1,235 observations.

Expected breaches: 62  
Actual breaches: 55  
Actual breach rate: 4.45%  
Expected breach rate: 5.00%

Kupiec test p-value: 0.3696

The model passes the Kupiec test at the 5% significance level.

## 6. Stress Testing

The portfolio was subjected to hypothetical market shocks of:

-2%, -5%, -10%, and -20%.

The historical worst daily return in the dataset was -12.98%, corresponding to a portfolio loss of approximately ₹1.30 lakh.

Under an extreme hypothetical -20% market crash, the portfolio would lose ₹2 lakh.

## 7. Conclusion

The project demonstrates multiple approaches to measuring market risk and evaluates the reliability of VaR estimates through backtesting.

The results show that different VaR methodologies can produce different risk estimates, highlighting the importance of using multiple risk measurement techniques.

Stress testing further demonstrates how portfolio losses can increase substantially during extreme market conditions.