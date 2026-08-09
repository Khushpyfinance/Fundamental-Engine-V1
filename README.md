# Fundamental Engine V1

Fundamental Engine V1 is a Python-based investment research and portfolio management system that connects fundamental analysis, systematic security selection, portfolio construction, risk management, performance analytics, and paper execution in a single workflow.

The system screens the S&P 500 universe, evaluates securities using a multi-factor framework, constructs a diversified target portfolio, monitors portfolio risk, tracks performance against SPY, and integrates with Alpaca Paper Trading for broker synchronization and paper execution.

---

## Overview

Fundamental Engine V1 was developed to explore how fundamental investment reasoning can be translated into a systematic and reproducible investment process.

Rather than treating security analysis, portfolio construction, risk management, and execution as separate tasks, the engine connects them through a modular workflow.

At a high level, the system:

1. Loads the investment universe and market data
2. Evaluates securities using multiple investment factors
3. Ranks securities across the investment universe
4. Constructs a target portfolio subject to portfolio constraints
5. Evaluates position, sector, and trading risk
6. Determines whether portfolio rebalancing is required
7. Generates proposed portfolio trades
8. Synchronizes and reconciles holdings with Alpaca Paper Trading
9. Tracks portfolio and benchmark performance
10. Stores analytical outputs for monitoring and further research

---

## System Architecture

```text
S&P 500 Universe
        │
        ▼
Market & Fundamental Data
        │
        ▼
Multi-Factor Scoring Engine
        │
        ▼
Security Ranking
        │
        ▼
Target Portfolio Construction
        │
        ▼
Portfolio & Risk Controls
        │
        ▼
Rebalancing & Trade Generation
        │
        ▼
Alpaca Paper Execution
        │
        ▼
Portfolio Reconciliation
        │
        ▼
Performance & Benchmark Analytics
        │
        ▼
SQLite / CSV Outputs / Streamlit Dashboard
```

The architecture separates the major components of the investment process while allowing them to operate as a connected system.

---

## Investment Methodology

Fundamental Engine V1 evaluates securities using a cross-sectional multi-factor framework built around five broad dimensions.

### Quality

The quality component evaluates characteristics associated with business profitability and capital efficiency, including measures such as:

- Profit margin
- Operating margin
- Return on equity

### Valuation

The valuation component incorporates relative valuation measures, including:

- Trailing P/E
- Forward P/E

### Growth

The growth component evaluates company growth characteristics using:

- Revenue growth

### Momentum

The momentum component incorporates market-price behavior using:

- Price position relative to the 52-week high

### Risk

The risk component incorporates balance-sheet leverage using:

- Debt-to-equity

These individual dimensions are combined into an overall security score used to rank companies across the investment universe.

The objective of V1 is not simply to identify securities with one attractive characteristic, but to combine several dimensions of company fundamentals and market behavior within a repeatable analytical framework.

---

## Investment Pipeline

### 1. Market Data Pipeline

The engine begins by loading the S&P 500 investment universe and collecting the market and fundamental information required by the scoring system.

The data layer includes:

- S&P 500 universe loading
- Fundamental data collection
- Market-price data
- Local data caching
- Cached-data reuse for faster execution

---

### 2. Security Scoring

The scoring engine transforms raw company information into comparable factor scores.

Securities are evaluated across:

- Quality
- Valuation
- Growth
- Momentum
- Risk

The factor scores are then combined to create an overall ranking across the investment universe.

This ranking becomes the input to portfolio construction.

---

### 3. Portfolio Construction

The portfolio builder converts security rankings into a target portfolio.

V1 constructs a portfolio of up to 20 securities while applying portfolio-level constraints.

Portfolio construction includes:

- Ranked security selection
- Target position sizing
- Maximum position limits
- Sector exposure limits
- Available-capital allocation

This prevents the security-ranking model from operating independently of portfolio risk considerations.

---

### 4. Risk Management

Risk controls operate at both the portfolio and trade levels.

The engine monitors:

- Individual position concentration
- Sector concentration
- Maximum order size
- Portfolio allocation limits
- Rebalancing conditions
- Invalid sell orders

Portfolio risk breaches can trigger the rebalancing workflow even when the normal rebalance schedule has not been reached.

The Alpaca execution layer is also restricted to paper trading mode.

---

### 5. Rebalancing & Trade Generation

The engine compares current holdings with the target portfolio and determines whether rebalancing is required.

Rebalancing can be triggered by:

- Scheduled rebalance rules
- Portfolio risk breaches
- Explicit rebalance settings

When rebalancing is required, the engine generates proposed BUY, SELL, or HOLD instructions and applies trade safety controls before orders can proceed to the execution layer.

---

### 6. Alpaca Paper Trading Integration

Fundamental Engine V1 integrates with Alpaca Paper Trading to connect the internal investment process with a simulated brokerage environment.

The integration supports:

- Paper-account connection
- Broker position retrieval
- Portfolio synchronization
- Broker portfolio valuation
- Holdings reconciliation
- Paper-order preview
- Paper-order submission
- Invalid-sell protection

When Alpaca is configured as the portfolio source of truth, broker holdings and portfolio values are used to synchronize the engine's internal portfolio state.

Live trading is intentionally blocked in V1.

---

### 7. Performance & Benchmark Analytics

The engine maintains portfolio history and evaluates performance over time.

Analytics include:

- Portfolio return tracking
- SPY benchmark comparison
- Alpha measurement
- Volatility
- Maximum drawdown
- Portfolio turnover
- Portfolio value history

Historical portfolio recording also includes safeguards designed to prevent abnormal valuation errors from contaminating the performance dataset.

---

## Streamlit Dashboard

Fundamental Engine includes a Streamlit interface for reviewing portfolio and analytical outputs.

The dashboard provides visibility into areas including:

- Portfolio holdings
- Portfolio performance
- Benchmark comparison
- Sector exposure
- Risk controls
- Rebalancing activity
- Trade generation

---

## Dashboard Preview

### Portfolio Holdings

![Portfolio Holdings](Screenshots/portfolio_holdings.png)

### Sector Exposure & Risk Controls

![Sector Exposure](Screenshots/sector_exposure.png)

### Trade Generation & Rebalancing

![Trade Analysis](Screenshots/trade_analysis.png)

---

## Data & Persistence

Fundamental Engine uses a combination of CSV outputs and SQLite persistence to maintain analytical and portfolio information.

Stored information includes areas such as:

- Current holdings
- Target portfolios
- Portfolio valuations
- Portfolio history
- Benchmark history
- Trade information
- Risk and rebalance outputs

This allows the engine to maintain state across runs and provides structured outputs for further analysis and dashboard reporting.

---

## Project Structure

The V1 repository uses a modular Python structure in which individual modules handle different parts of the investment workflow.

```text
Fundamental-Engine-V1/
│
├── Data/
│   └── Investment universe and source data
│
├── Database/
│   └── Persistent database files
│
├── Outputs/
│   └── Generated portfolio, analytics, and trading outputs
│
├── Screenshots/
│   └── Dashboard and system previews
│
├── Main.py
│   └── Main orchestration pipeline
│
├── Data_loader.py
│   └── Market and fundamental data pipeline
│
├── Scorer.py
│   └── Multi-factor security scoring
│
├── Portfolio_builder.py
│   └── Target portfolio construction
│
├── Portfolio_valuation.py
│   └── Portfolio valuation
│
├── Portfolio_state.py
│   └── Portfolio state management
│
├── Portfolio_sync.py
│   └── Broker and engine synchronization
│
├── Portfolio_analytics.py
│   └── Portfolio analytics
│
├── Sector_analytics.py
│   └── Sector exposure analytics
│
├── Safety_controls.py
│   └── Portfolio and trade safety controls
│
├── Rebalance_scheduler.py
│   └── Rebalancing logic
│
├── Rebalance_report.py
│   └── Rebalance reporting
│
├── Order_generator.py
│   └── Trade generation
│
├── Alpaca_executor.py
│   └── Alpaca paper execution
│
├── Benchmark_engine.py
│   └── SPY benchmark tracking
│
├── Performance_engine.py
│   └── Performance calculations
│
├── Performance_tracker.py
│   └── Historical performance tracking
│
├── Trade_analysis.py
│   └── Trading analytics
│
├── Trade_logger.py
│   └── Trade history
│
├── Database_manager.py
│   └── SQLite persistence
│
├── Frontend_app.py
│   └── Streamlit dashboard
│
├── Config.py
│   └── Engine configuration
│
└── requirements.txt
```

---

## Technology Stack

- **Python** — application and investment logic
- **Pandas** — data processing and portfolio analytics
- **NumPy** — numerical operations
- **SQLite** — persistent analytical storage
- **Streamlit** — interactive portfolio dashboard
- **yFinance** — market and fundamental data
- **Alpaca API** — paper brokerage integration

---

## Installation

Clone the repository:

```bash
git clone https://github.com/Khushpyfinance/Fundamental-Engine-V1.git
cd Fundamental-Engine-V1
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment.

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

---

## Alpaca Configuration

Alpaca credentials are loaded through environment variables and should not be stored directly in the repository.

Create a local `.env` file containing the required paper-trading credentials and configuration.

The repository's `.gitignore` excludes `.env` files from version control.

Fundamental Engine V1 is designed for **Alpaca Paper Trading only**. The execution layer explicitly blocks non-paper operation.

---

## Running Fundamental Engine

Run the main investment pipeline:

```bash
python Main.py
```

The engine will execute the configured workflow, including data loading, portfolio synchronization, security analysis, portfolio construction, risk checks, performance analytics, rebalancing logic, and paper-execution processing.

---

## Launching the Dashboard

Run the Streamlit frontend:

```bash
streamlit run Frontend_app.py
```

---

## Current Status

Fundamental Engine V1 is complete and currently operating in paper trading mode.

The system is in an observation phase focused on monitoring:

- Portfolio behavior
- Benchmark-relative performance
- Portfolio turnover
- Risk controls
- Rebalancing activity
- Paper-execution behavior

V1 serves as the architectural foundation for future versions of the Fundamental Engine.

---

## V1 Scope & Future Development

V1 was primarily designed to establish the end-to-end architecture of a systematic investment platform.

The current factor framework is intentionally interpretable and relatively simple. V1 does not attempt to establish that the selected factors or factor weights produce persistent predictive alpha.

Future development may include:

- Enhanced valuation models
- Expanded quality analysis
- Historical factor research
- Statistical factor validation
- Advanced portfolio risk analytics
- Scenario analysis
- Research workflow improvements
- More sophisticated portfolio construction
- Further automation of the investment research process

These areas are intended to form part of the evolution toward future versions of the Fundamental Engine.

---

## Disclaimer

This project is intended for educational and research purposes only.

Nothing in this repository constitutes investment advice or a recommendation to buy or sell securities.

The brokerage integration is designed for paper trading and research purposes.

---

## Repository Use

This repository documents the development of Fundamental Engine V1 as a portfolio project in systematic investment research, portfolio analytics, and financial software development.

The codebase is intended to demonstrate the architecture, analytical reasoning, and engineering process behind the system.