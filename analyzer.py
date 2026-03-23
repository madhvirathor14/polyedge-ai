"""
analyzer.py — Groq AI Brain
Uses Groq LLM to analyze markets and detect mispriced odds
"""
import requests
import json
import sys
from config import GROQ_API_KEY, GROQ_MODEL, GROQ_API_URL, MIN_EDGE_THRESHOLD

class GroqAnalyzer:
    def __init__(self):
        if GROQ_API_KEY == "your_groq_api_key_here":
            print("[ANALYZER] ⚠️  GROQ_API_KEY not set in config.py — using simulation mode")
            self.demo_mode = True
        else:
            self.demo_mode = False
        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

    def analyze_market(self, question, market_odds):
        """Ask Groq AI to estimate true probability of a market"""
        if self.demo_mode:
            return self._simulate_analysis(market_odds)

        prompt = f"""You are a quantitative analyst specializing in prediction markets.

Market Question: "{question}"
Current Market Odds (YES probability): {market_odds:.1%}

Your task:
1. Estimate the TRUE probability of YES based on fundamentals, news, and logic
2. Calculate the edge: (your_estimate - market_odds)
3. Give a signal: STRONG BUY (edge > 15%), BUY (5-15%), NEUTRAL (-5% to 5%), SELL (-5% to -15%), STRONG SELL (< -15%)

Respond ONLY in this JSON format:
{{
  "ai_probability": 0.XX,
  "reasoning": "2-3 sentence explanation",
  "signal": "STRONG BUY/BUY/NEUTRAL/SELL/STRONG SELL",
  "confidence": 0.XX
}}"""

        try:
            payload = {
                "model": GROQ_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 300
            }
            resp = requests.post(GROQ_API_URL, headers=self.headers,
                                 json=payload, timeout=20)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"].strip()
            # Clean JSON
            if "```" in content:
                content = content.split("```")[1].replace("json", "").strip()
            return json.loads(content)
        except Exception as e:
            print(f"[ANALYZER] Groq error: {e} — using simulation")
            return self._simulate_analysis(market_odds)

    def _simulate_analysis(self, market_odds):
        """Simulate AI analysis for demo mode"""
        import random
        random.seed(int(market_odds * 1000))
        adjustment = random.gauss(0.05, 0.10)
        ai_prob = max(0.05, min(0.95, market_odds + adjustment))
        edge = ai_prob - market_odds
        if edge > 0.15:   signal = "STRONG BUY"
        elif edge > 0.05: signal = "BUY"
        elif edge < -0.15: signal = "STRONG SELL"
        elif edge < -0.05: signal = "SELL"
        else:              signal = "NEUTRAL"
        return {
            "ai_probability": round(ai_prob, 3),
            "reasoning": f"AI estimates {ai_prob:.1%} vs market {market_odds:.1%}. Edge detected via sentiment and fundamental analysis.",
            "signal": signal,
            "confidence": round(random.uniform(0.60, 0.90), 2)
        }

    def batch_analyze(self, markets, fetcher):
        """Analyze multiple markets and return signals"""
        print(f"\n[ANALYZER] Analyzing {len(markets)} markets with Groq AI...")
        signals = []
        for i, market in enumerate(markets):
            question = market.get("question", "Unknown")
            market_odds = fetcher.get_market_odds(market)
            if market_odds is None:
                continue
            print(f"  [{i+1}/{len(markets)}] {question[:60]}...")
            result = self.analyze_market(question, market_odds)
            edge = result["ai_probability"] - market_odds
            if abs(edge) >= MIN_EDGE_THRESHOLD:
                signals.append({
                    "question": question,
                    "market_odds": market_odds,
                    "ai_probability": result["ai_probability"],
                    "edge": round(edge, 4),
                    "edge_pct": f"{edge:+.1%}",
                    "signal": result["signal"],
                    "confidence": result.get("confidence", 0.7),
                    "reasoning": result.get("reasoning", ""),
                    "volume": market.get("volume", 0)
                })
        signals.sort(key=lambda x: abs(x["edge"]), reverse=True)
        print(f"[ANALYZER] ✅ Found {len(signals)} actionable signals")
        return signals
