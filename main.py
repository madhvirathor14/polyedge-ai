"""
main.py — PolyEdge AI Entry Point
Run this file to start the system
"""
import json
import os
import sys
from datetime import datetime

from fetcher import PolymarketFetcher
from analyzer import GroqAnalyzer
from backtest import Backtester

def print_banner():
    print("""
██████╗  ██████╗ ██╗   ██╗    ███████╗██████╗  ██████╗ ███████╗
██╔══██╗██╔═══██╗██║   ██║    ██╔════╝██╔══██╗██╔════╝ ██╔════╝
██████╔╝██║   ██║██║   ██║    █████╗  ██║  ██║██║  ███╗█████╗
██╔═══╝ ██║   ██║██║   ██║    ██╔══╝  ██║  ██║██║   ██║██╔══╝
██║     ╚██████╔╝╚██████╔╝    ███████╗██████╔╝╚██████╔╝███████╗
╚═╝      ╚═════╝  ╚═════╝     ╚══════╝╚═════╝  ╚═════╝ ╚══════╝
         AI-Powered Prediction Market Trading System
         Orderflow 001 Hackathon Submission
    """)

def run_live_analysis():
    """Run live market analysis"""
    fetcher = PolymarketFetcher()
    analyzer = GroqAnalyzer()

    # Fetch markets
    markets = fetcher.get_active_markets(limit=50)

    # Analyze with Groq AI
    signals = analyzer.batch_analyze(markets, fetcher)

    # Save signals
    os.makedirs("results", exist_ok=True)
    with open("results/live_signals.json", "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "markets_scanned": len(markets),
            "signals_found": len(signals),
            "signals": signals
        }, f, indent=2)

    return markets, signals

def run_backtest():
    """Run historical backtest"""
    fetcher = PolymarketFetcher()
    backtester = Backtester()

    historical = fetcher.get_historical_markets(days=90)
    results = backtester.run(historical)
    backtester.save_results()
    return results

def generate_dashboard_data(markets, signals, backtest_results):
    """Generate JSON data for dashboard"""
    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "summary": {
            "markets_scanned": len(markets),
            "signals_found": len(signals),
            "win_rate": backtest_results.get("win_rate_pct", "N/A"),
            "total_return": backtest_results.get("total_return_pct", "N/A"),
            "sharpe_ratio": backtest_results.get("sharpe_ratio", 0),
            "max_drawdown": backtest_results.get("max_drawdown_pct", "N/A"),
            "total_trades": backtest_results.get("total_trades", 0),
        },
        "top_signals": signals[:5],
        "backtest": backtest_results
    }
    os.makedirs("results", exist_ok=True)
    with open("results/dashboard_data.json", "w") as f:
        json.dump(data, f, indent=2)
    print("\n[MAIN] Dashboard data saved → results/dashboard_data.json")
    return data

def main():
    print_banner()
    print(f"[MAIN] Starting PolyEdge AI — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Step 1: Live Analysis
    print("[MAIN] Step 1/3 — Live Market Analysis")
    markets, signals = run_live_analysis()

    # Step 2: Backtest
    print("\n[MAIN] Step 2/3 — Running Backtest")
    backtest_results = run_backtest()

    # Step 3: Generate Dashboard Data
    print("\n[MAIN] Step 3/3 — Generating Dashboard")
    data = generate_dashboard_data(markets, signals, backtest_results)

    # Final Summary
    print("\n" + "="*55)
    print("  POLYEDGE AI — SYSTEM COMPLETE")
    print("="*55)
    print(f"  Markets Scanned:   {len(markets)}")
    print(f"  Signals Found:     {len(signals)}")
    if signals:
        top = signals[0]
        print(f"\n  TOP SIGNAL:")
        print(f"  {top['question'][:50]}...")
        print(f"  Market: {top['market_odds']:.1%} | AI: {top['ai_probability']:.1%} | Edge: {top['edge_pct']}")
        print(f"  Signal: {top['signal']}")
    print(f"\n  Backtest Win Rate: {backtest_results.get('win_rate_pct')}")
    print(f"  Total Return:      {backtest_results.get('total_return_pct')}")
    print(f"  Sharpe Ratio:      {backtest_results.get('sharpe_ratio')}")
    print("="*55)
    print("\n  Open dashboard.html in browser to see full UI")
    print("  Results saved in results/ folder")

if __name__ == "__main__":
    main()
