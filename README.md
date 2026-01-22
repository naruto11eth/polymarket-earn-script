# Polymarket Holding Rewards Analysis

Analyze participation in Polymarket's Holding Rewards (Earn) program using public APIs.

## Quick Start

```bash
# Install dependency
pip3 install requests

# Run analysis
python3 analyze_holding_rewards.py
```

No API keys required.

## Sample Output

```
#   Market Name                                                   Volume  LP Deposits  Holders
----------------------------------------------------------------------------------------------------
1   Will Spain win the 2026 FIFA World Cup?                       $1.15M      $744.6K      606
2   Will England win the 2026 FIFA World Cup?                     $1.04M      $768.7K      641
...
157 2026 Balance of Power: Other                                 $236.4K      $114.7K       40
----------------------------------------------------------------------------------------------------
GRAND TOTAL                                                    $1009.01M     $160.97M    12010

╔══════════════════════════════════════════════════════════════╗
║                    HOLDING REWARDS SUMMARY                    ║
╠══════════════════════════════════════════════════════════════╣
║  Total Markets Enabled:                 157                   ║
║  Total Trading Volume:            $1009.01M                   ║
║  Total LP Deposits:                $160.97M                   ║
║  Total Unique Holders:                12010                   ║
╚══════════════════════════════════════════════════════════════╝
```

---

## What This Shows

| Metric | Description |
|--------|-------------|
| **Total Holders** | Unique wallets with positions in rewards-enabled markets |
| **Position Values** | USD value of each holder's shares (shares × current price) |
| **Verification** | Confirms holders are receiving reward payouts |

---

## API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /markets?holding_rewards_enabled=true` | List rewards-enabled markets |
| `GET /holders?market={conditionId}` | Get holders & positions for a market |
| `GET /activity?user={address}&type=REWARD` | Get user's reward payouts |

### Examples

**Get all holding rewards markets:**
```bash
curl 'https://gamma-api.polymarket.com/markets?holding_rewards_enabled=true&active=true&closed=false'
```

**Get holders with position sizes:**
```bash
curl 'https://data-api.polymarket.com/holders?market=0xaf9d0e448129a9f657f851d49495ba4742055d80e0ef1166ba0ee81d4d594214&limit=100'
```

**Check a user's reward payouts:**
```bash
curl 'https://data-api.polymarket.com/activity?user=0xf9b71663d723d28fa455db659098e1dacde860a4&type=REWARD'
```

---

## How Verification Works

The script verifies data accuracy in 3 ways:

### 1. Market Filter
Only markets with `holding_rewards_enabled=true` are included. This is the official Polymarket flag.

### 2. Holder Data Source
Holder data comes from the same Data API that powers the Polymarket UI. The response includes:
- `proxyWallet` - User's wallet address
- `amount` - Number of shares held
- `outcomeIndex` - 0=YES, 1=NO
- `name` - Display name (if public)

### 3. Reward Activity Check
We verify holders receive payouts by checking their activity:
```bash
curl 'https://data-api.polymarket.com/activity?user=0x...&type=REWARD'
```

Example verified payout:
```json
{
  "type": "REWARD",
  "usdcSize": 33.94,
  "timestamp": 1768953606
}
```

---

## Position Value Calculation

Position value = `shares × current_price`

Example:
- Holder has 19,894 YES shares
- Current YES price = $0.016
- Position value = 19,894 × 0.016 = **$318.30**

The script gets prices from `outcomePrices` in the market data:
```json
{
  "question": "Will Trump deport less than 250,000?",
  "outcomePrices": ["0.016", "0.984"]  // [YES, NO]
}
```

---

## Output

The script shows:

1. **Market breakdown** - Holders and total value per market
2. **Top holders table** - Ranked by USD position value
3. **Verification results** - Confirms reward payouts
4. **Summary stats** - Total holders, total value

### Sample Output

```
TOP HOLDERS BY POSITION VALUE
======================================================================

  Rank  Name                 Side        Shares    Price    USD Value
  -----------------------------------------------------------------
  1     0xa5ef39c3           NO          73,753 $ 0.996 $    73,421
  2     CrazyB1-ch           NO          38,042 $ 0.982 $    37,338
  3     How.Dare.You         NO          25,821 $ 0.993 $    25,640
```

---

## Files

| File | Description |
|------|-------------|
| `analyze_holding_rewards.py` | Main analysis script |
| `holding_rewards_data.json` | Full exported data |
| `README.md` | This documentation |

---

## Exported Data Structure

```json
{
  "timestamp": "2026-01-22T...",
  "summary": {
    "total_markets": 20,
    "total_unique_holders": 1307,
    "total_position_value_usd": 1242497
  },
  "markets": [
    {
      "question": "Will Trump deport less than 250,000?",
      "condition_id": "0x...",
      "holders": 40,
      "total_usd_value": 86606,
      "yes_price": 0.016,
      "no_price": 0.984
    }
  ],
  "top_holders": [
    {
      "wallet": "0x...",
      "name": "siick",
      "shares": 19894,
      "side": "YES",
      "price": 0.016,
      "usd_value": 318
    }
  ],
  "all_holder_addresses": ["0x...", "0x...", ...]
}
```

---

## Manual Verification Commands

```bash
# 1. Verify a market has rewards enabled
curl 'https://gamma-api.polymarket.com/markets/561263' | jq '.holding_rewards_enabled'

# 2. Check a user's reward history
curl 'https://data-api.polymarket.com/activity?user=0xf9b71663d723d28fa455db659098e1dacde860a4&type=REWARD'

# 3. Check a user's current positions
curl 'https://data-api.polymarket.com/positions?user=0xf9b71663d723d28fa455db659098e1dacde860a4'

# 4. Get market price for value calculation
curl 'https://gamma-api.polymarket.com/markets?conditionId=0xaf9d...' | jq '.outcomePrices'
```

---

## Notes

- **No API keys required** - all endpoints are public
- **Data freshness** - APIs return current state
- **Multi-wallet users** - one person may have multiple wallets
- **Activity types** - REWARD = Holding Rewards, YIELD = other yield programs

## API Note

The API query parameter `holding_rewards_enabled=true` does not work correctly. Instead, fetch all markets and filter by `holdingRewardsEnabled == True`:

```python
# This doesn't work reliably:
# GET /markets?holding_rewards_enabled=true

# This works:
all_markets = requests.get("/markets?active=true&limit=1000").json()
earn_markets = [m for m in all_markets if m.get("holdingRewardsEnabled") == True]
```

---

## Resources

- [Polymarket Docs](https://docs.polymarket.com)
- [Gamma API](https://gamma-api.polymarket.com)
- [Data API](https://data-api.polymarket.com)
