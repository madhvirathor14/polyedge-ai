"""
fetcher.py — Polymarket Data Engine
Fetches live markets and odds from Polymarket (no API key needed)
"""
import requests
import json
import random
from datetime import datetime, timedelta
from config import POLYMARKET_GAMMA_API

class PolymarketFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "PolyEdge-AI/1.0",
            "Accept": "application/json"
        })

    def get_active_markets(self, limit=50):
        print(f"[FETCHER] Fetching top {limit} active markets...")
        try:
            url = f"{POLYMARKET_GAMMA_API}/markets"
            params = {"active": "true", "closed": "false", "limit": limit,
                      "order": "volume24hr", "ascending": "false"}
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            markets = resp.json()
            print(f"[FETCHER] Got {len(markets)} markets")
            return markets
        except Exception as e:
            print(f"[FETCHER] API unavailable ({e}) — using demo data")
            return self._demo_markets()

    def get_market_odds(self, market):
        try:
            prices = market.get("outcomePrices", "[]")
            if isinstance(prices, str):
                prices = json.loads(prices)
            if prices and len(prices) > 0:
                return float(prices[0])
        except:
            pass
        return None

    def get_historical_markets(self, days=90):
        print(f"[FETCHER] Fetching historical markets (last {days} days)...")
        try:
            url = f"{POLYMARKET_GAMMA_API}/markets"
            params = {"closed": "true", "limit": 100}
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"[FETCHER] Using demo historical data")
            return self._demo_historical()

    def _demo_markets(self):
        return [
            {"id":"1","question":"Will Fed cut rates before June 2026?",
             "outcomePrices":"[0.42, 0.58]","outcomes":'["Yes","No"]',"volume":850000},
            {"id":"2","question":"Will BTC hit $120k before July 2026?",
             "outcomePrices":"[0.31, 0.69]","outcomes":'["Yes","No"]',"volume":1200000},
            {"id":"3","question":"Will India GDP growth exceed 7% in 2026?",
             "outcomePrices":"[0.55, 0.45]","outcomes":'["Yes","No"]',"volume":320000},
            {"id":"4","question":"Will ETH flip BTC market cap in 2026?",
             "outcomePrices":"[0.18, 0.82]","outcomes":'["Yes","No"]',"volume":560000},
            {"id":"5","question":"Will US enter recession in 2026?",
             "outcomePrices":"[0.29, 0.71]","outcomes":'["Yes","No"]',"volume":940000},
            {"id":"6","question":"Will Apple release AR glasses in 2026?",
             "outcomePrices":"[0.38, 0.62]","outcomes":'["Yes","No"]',"volume":430000},
            {"id":"7","question":"Will Ethereum 2.0 staking yield drop below 3%?",
             "outcomePrices":"[0.61, 0.39]","outcomes":'["Yes","No"]',"volume":280000},
            {"id":"8","question":"Will S&P 500 hit 6500 before April 2026?",
             "outcomePrices":"[0.47, 0.53]","outcomes":'["Yes","No"]',"volume":1100000},
        ]

    def _demo_historical(self):
        random.seed(42)
        markets = []
        for i in range(100):
            market_odds = round(random.uniform(0.15, 0.85), 2)
            ai_odds = market_odds + random.gauss(0.06, 0.09)
            ai_odds = max(0.05, min(0.95, ai_odds))
            edge = ai_odds - market_odds
            outcome = 1 if (random.random() < ai_odds) else 0
            markets.append({
                "id": str(i),
                "question": f"Historical Market #{i+1}",
                "market_odds": market_odds,
                "ai_estimate": round(ai_odds, 2),
                "edge": round(edge, 2),
                "outcome": outcome,
                "volume": random.randint(50000, 2000000)
            })
        return markets
