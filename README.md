# Fundamental Engine V1

## Overview

Fundamental Engine V1 is a Python-based portfolio management and investment research platform designed to automate the long-term investing workflow.

The system screens the S&P 500 universe, ranks securities using a multi-factor scoring framework, constructs diversified portfolios, applies risk controls, tracks benchmark performance, and integrates with Alpaca Paper Trading for automated execution.

This project was developed as part of my journey toward quantitative and fundamental investment research.

---

## Key Features

### Market Data Pipeline

* S&P 500 universe loading
* Fundamental and market data collection
* Data caching for faster execution

### Stock Scoring Engine

* Multi-factor ranking system
* Fundamental and momentum-based scoring
* Security ranking across the full universe

### Portfolio Construction

* 20-stock target portfolio
* Position sizing controls
* Sector exposure limits

### Risk Management

* Position concentration checks
* Sector concentration checks
* Trade safety controls
* Rebalance monitoring

### Performance Analytics

* Portfolio return tracking
* Benchmark comparison (SPY)
* Alpha measurement
* Drawdown analysis
* Portfolio turnover tracking

### Execution Layer

* Manual execution mode
* Alpaca Paper Trading integration
* Broker synchronization
* Portfolio reconciliation

### Dashboard

* Streamlit frontend
* Portfolio monitoring
* Holdings analysis
* Performance analytics
* Rebalance reporting

---

## Technology Stack

* Python
* Pandas
* NumPy
* SQLite
* Streamlit
* yFinance
* Alpaca API

---

## Project Architecture

Data Layer → Scoring Engine → Portfolio Construction → Risk Controls → Analytics Layer → Execution Layer → Dashboard

---

## Current Status

Fundamental Engine V1 is complete and currently operating in paper trading mode.

The project is now in an observation phase focused on monitoring portfolio behavior, benchmark performance, turnover, and rebalancing activity before future development begins on Fundamental Engine V2.

---

## Future Development

Potential areas for Fundamental Engine V2:

* Enhanced valuation models
* Quality scoring framework
* Historical factor research
* Advanced risk analytics
* Scenario analysis
* Research workflow improvements

---

## Disclaimer

This project is intended for educational and research purposes only.

Nothing in this repository constitutes investment advice or a recommendation to buy or sell securities.

## Dashboard Preview

### Portfolio Holdings

## Dashboard Preview

### Portfolio Holdings

![Portfolio Holdings](Screenshots/portfolio_holdings.png)

### Sector Exposure & Risk Controls

![Sector Exposure](Screenshots/sector_exposure.png)

### Trade Generation & Rebalancing

![Trade Analysis](Screenshots/trade_analysis.png)