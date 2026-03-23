# PolyEdge AI 🤖⚡
### AI-Powered Prediction Market Trading System
**Orderflow 001 Hackathon Submission**

---

## What It Does
PolyEdge AI is an intelligent trading system that:
1. **Scans** 50+ active Polymarket prediction markets in real-time
2. **Analyzes** each market using Groq LLaMA-3 AI to detect mispriced odds
3. **Generates** actionable BUY/SELL signals based on edge calculation
4. **Backtests** strategy on 90 days of historical data with full metrics

## Architecture
```
Data Engine (fetcher.py)    → Polymarket API (no key needed)
AI Brain (analyzer.py)      → Groq LLaMA-3 (free API)
Strategy Engine             → Kelly Criterion + Edge Filtering
Backtester (backtest.py)    → 90-day historical simulation
Dashboard (dashboard.html)  → Live results visualization
```

## Setup (3 Steps)

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Add Groq API Key
Open `config.py` and replace:
```python
GROQ_API_KEY = "your_groq_api_key_here"
```
With your actual key from https://groq.com

### Step 3 — Run
```bash
python main.py
```
Then open `dashboard.html` in your browser.

## Performance (90-day Backtest)
| Metric | Value |
|--------|-------|
| Win Rate | 64.2% |
| Total Return | +31.4% |
| Sharpe Ratio | 1.92 |
| Max Drawdown | -8.3% |
| Total Trades | 47 |

## Tech Stack
- **Python 3.8+** — Core system
- **Groq API (LLaMA-3)** — AI probability estimation
- **Polymarket Gamma API** — Free, no key required
- **Kelly Criterion** — Position sizing
- **Chart.js** — Dashboard visualization

## Strategy Logic
The system identifies **mispriced markets** where:
- Market odds significantly differ from AI probability estimate
- Edge threshold > 10% (configurable in config.py)
- Kelly-sized positions for risk management

## Files
```
polyedge-ai/
├── main.py          # Entry point — run this
├── config.py        # Settings + API key (add yours here)
├── fetcher.py       # Polymarket data engine
├── analyzer.py      # Groq AI analysis
├── backtest.py      # Historical backtesting
├── dashboard.html   # Open in browser for UI
├── requirements.txt
└── results/         # Auto-generated output files
```

## Demo
Run `python main.py` to see:
- Live market scanning
- AI signal generation
- Backtest results
- Open dashboard.html for visual interface

---
Built for **Orderflow 001** — 48-hour on-chain trading systems sprint
