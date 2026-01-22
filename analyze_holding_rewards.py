#!/usr/bin/env python3
"""
Polymarket Holding Rewards Analysis

Shows all holding rewards enabled markets with:
- Market name
- Total volume
- Total LP deposits (position value)
- Holder count

Usage:
    python3 analyze_holding_rewards.py
"""

import requests
import json
from typing import Dict, List, Tuple
from datetime import datetime
import time
import sys

# ============================================================================
# API ENDPOINTS
# ============================================================================

GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"

# ============================================================================
# FUNCTIONS
# ============================================================================

def get_holding_rewards_markets() -> List[Dict]:
    """Get all markets with holding rewards enabled"""
    url = f"{GAMMA_API}/markets"
    # Fetch more markets and filter client-side (API filter is unreliable)
    params = {
        "active": "true",
        "closed": "false",
        "limit": 1000
    }
    try:
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        all_markets = response.json()
        # Filter for holdingRewardsEnabled=True
        return [m for m in all_markets if m.get("holdingRewardsEnabled") == True]
    except Exception as e:
        print(f"Error fetching markets: {e}")
        return []


def get_market_holders(condition_id: str, limit: int = 1000) -> List[Dict]:
    """Get all holders for a specific market"""
    url = f"{DATA_API}/holders"
    params = {"market": condition_id, "limit": limit}
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return []


def parse_prices(market: Dict) -> Tuple[float, float]:
    """Parse Yes/No prices from market data"""
    try:
        prices = json.loads(market.get("outcomePrices", "[0.5, 0.5]"))
        return float(prices[0]), float(prices[1])
    except:
        return 0.5, 0.5


def calculate_total_deposits(holders_data: List[Dict], yes_price: float, no_price: float) -> Tuple[float, int, set]:
    """Calculate total USD value of all positions in a market"""
    total_value = 0
    unique_wallets = set()

    for token_data in holders_data:
        holders = token_data.get("holders", [])
        for holder in holders:
            wallet = holder.get("proxyWallet", "").lower()
            amount = holder.get("amount", 0)
            outcome_index = holder.get("outcomeIndex", 0)

            price = yes_price if outcome_index == 0 else no_price
            total_value += amount * price

            if wallet:
                unique_wallets.add(wallet)

    return total_value, len(unique_wallets), unique_wallets


def format_number(n: float) -> str:
    """Format number with commas"""
    if n >= 1_000_000:
        return f"${n/1_000_000:.2f}M"
    elif n >= 1_000:
        return f"${n/1_000:.1f}K"
    else:
        return f"${n:.0f}"


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "=" * 100)
    print("POLYMARKET HOLDING REWARDS - MARKET OVERVIEW")
    print("=" * 100)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Fetch markets
    print("Fetching holding rewards enabled markets...\n")
    markets = get_holding_rewards_markets()

    if not markets:
        print("No markets found or API error")
        sys.exit(1)

    # Table header
    print(f"{'#':<3} {'Market Name':<55} {'Volume':>12} {'LP Deposits':>12} {'Holders':>8}")
    print("-" * 100)

    # Process each market
    all_wallets = set()
    market_data = []
    grand_total_volume = 0
    grand_total_deposits = 0

    for i, market in enumerate(markets, 1):
        question = market.get("question", "Unknown")
        condition_id = market.get("conditionId", "")
        volume = float(market.get("volume", 0) or 0)
        yes_price, no_price = parse_prices(market)

        # Get holders and calculate deposits
        holders_data = get_market_holders(condition_id) if condition_id else []
        deposits, holder_count, wallets = calculate_total_deposits(holders_data, yes_price, no_price)

        all_wallets.update(wallets)
        grand_total_volume += volume
        grand_total_deposits += deposits

        market_data.append({
            "name": question,
            "condition_id": condition_id,
            "volume": volume,
            "deposits": deposits,
            "holders": holder_count,
            "yes_price": yes_price,
            "no_price": no_price
        })

        # Print row
        name_display = question[:53] + ".." if len(question) > 55 else question
        print(f"{i:<3} {name_display:<55} {format_number(volume):>12} {format_number(deposits):>12} {holder_count:>8}")

        time.sleep(0.15)

    # Grand total
    print("-" * 100)
    print(f"{'GRAND TOTAL':<59} {format_number(grand_total_volume):>12} {format_number(grand_total_deposits):>12} {len(all_wallets):>8}")
    print("=" * 100)

    # Summary box
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    HOLDING REWARDS SUMMARY                    ║
╠══════════════════════════════════════════════════════════════╣
║  Total Markets Enabled:              {len(markets):>6}                   ║
║  Total Trading Volume:         {format_number(grand_total_volume):>12}                   ║
║  Total LP Deposits:            {format_number(grand_total_deposits):>12}                   ║
║  Total Unique Holders:               {len(all_wallets):>6}                   ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Export to JSON
    export_data = {
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_markets": len(markets),
            "total_volume_usd": grand_total_volume,
            "total_lp_deposits_usd": grand_total_deposits,
            "total_unique_holders": len(all_wallets)
        },
        "markets": market_data,
        "all_holder_addresses": list(all_wallets)
    }

    with open("holding_rewards_data.json", "w") as f:
        json.dump(export_data, f, indent=2)

    print(f"Data exported to holding_rewards_data.json\n")


if __name__ == "__main__":
    main()
