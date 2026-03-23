"""
backtest.py — Strategy Backtester
Simulates PolyEdge AI strategy on historical Polymarket data
"""
import json
import math
from config import INITIAL_CAPITAL, KELLY_FRACTION, MIN_EDGE_THRESHOLD

class Backtester:
    def __init__(self):
        self.initial_capital = INITIAL_CAPITAL
        self.results = {}

    def kelly_position_size(self, capital, probability, odds=1.0):
        """Kelly Criterion for optimal position sizing"""
        q = 1 - probability
        kelly = (probability * odds - q) / odds
        kelly = max(0, kelly)  # No negative bets
        return capital * kelly * KELLY_FRACTION  # Fractional Kelly (safer)

    def run(self, historical_markets):
        """Run backtest on historical markets"""
        print(f"\n[BACKTEST] Running strategy on {len(historical_markets)} historical markets...")

        capital = self.initial_capital
        trades = []
        wins = 0
        losses = 0
        total_edge_captured = 0
        peak_capital = capital
        max_drawdown = 0

        for market in historical_markets:
            # Support both real API format and demo format
            if "market_odds" in market:
                market_odds = market["market_odds"]
                ai_prob = market["ai_estimate"]
                outcome = market["outcome"]
            else:
                continue

            edge = ai_prob - market_odds
            if abs(edge) < MIN_EDGE_THRESHOLD:
                continue

            # Determine bet direction
            if edge > 0:
                bet_prob = ai_prob
                bet_on_yes = True
            else:
                bet_prob = 1 - ai_prob
                bet_on_yes = False

            position = self.kelly_position_size(capital, bet_prob)
            position = min(position, capital * 0.15)  # Max 15% per trade

            # Calculate pnl
            if bet_on_yes:
                won = (outcome == 1)
            else:
                won = (outcome == 0)

            if won:
                pnl = position * (1 / market_odds - 1) if bet_on_yes else position * (1 / (1 - market_odds) - 1)
                wins += 1
            else:
                pnl = -position
                losses += 1

            capital += pnl
            total_edge_captured += abs(edge)

            # Track drawdown
            if capital > peak_capital:
                peak_capital = capital
            drawdown = (peak_capital - capital) / peak_capital
            max_drawdown = max(max_drawdown, drawdown)

            trades.append({
                "question": market.get("question", "Market"),
                "market_odds": market_odds,
                "ai_estimate": ai_prob,
                "edge": round(edge, 4),
                "position": round(position, 2),
                "pnl": round(pnl, 2),
                "won": won,
                "capital_after": round(capital, 2)
            })

        total_trades = wins + losses
        win_rate = wins / total_trades if total_trades > 0 else 0
        total_return = (capital - self.initial_capital) / self.initial_capital
        avg_edge = total_edge_captured / total_trades if total_trades > 0 else 0

        # Sharpe Ratio (simplified)
        if trades:
            pnls = [t["pnl"] for t in trades]
            avg_pnl = sum(pnls) / len(pnls)
            std_pnl = (sum((p - avg_pnl)**2 for p in pnls) / len(pnls))**0.5
            sharpe = (avg_pnl / std_pnl * math.sqrt(252)) if std_pnl > 0 else 0
        else:
            sharpe = 0

        self.results = {
            "total_trades": total_trades,
            "wins": wins,
            "losses": losses,
            "win_rate": round(win_rate, 4),
            "win_rate_pct": f"{win_rate:.1%}",
            "initial_capital": self.initial_capital,
            "final_capital": round(capital, 2),
            "total_return": round(total_return, 4),
            "total_return_pct": f"{total_return:+.1%}",
            "sharpe_ratio": round(sharpe, 2),
            "max_drawdown": round(max_drawdown, 4),
            "max_drawdown_pct": f"{max_drawdown:.1%}",
            "avg_edge": round(avg_edge, 4),
            "trades": trades[-20:]  # Last 20 for display
        }

        self._print_results()
        return self.results

    def _print_results(self):
        r = self.results
        print("\n" + "="*50)
        print("  POLYEDGE AI — BACKTEST RESULTS")
        print("="*50)
        print(f"  Total Trades:      {r['total_trades']}")
        print(f"  Win Rate:          {r['win_rate_pct']}")
        print(f"  Initial Capital:   ${r['initial_capital']:,.2f}")
        print(f"  Final Capital:     ${r['final_capital']:,.2f}")
        print(f"  Total Return:      {r['total_return_pct']}")
        print(f"  Sharpe Ratio:      {r['sharpe_ratio']}")
        print(f"  Max Drawdown:      {r['max_drawdown_pct']}")
        print(f"  Avg Edge/Trade:    {r['avg_edge']:.1%}")
        print("="*50)

    def save_results(self, filepath="results/backtest_results.json"):
        import os
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(self.results, f, indent=2)
        print(f"[BACKTEST] Results saved to {filepath}")
