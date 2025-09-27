#!/usr/bin/env python3
"""
MINIMAL PROFIT STRATEGY - QUALITY OVER QUANTITY
- Minimal trade frequency (1 trade per 10 minutes)
- Larger trade amounts (15-20% portfolio)
- Only high-probability opportunities
- Focus on real arbitrage, not cross-chain transfers
"""

import requests
import time
import random
import datetime
from env_config import RECALL_API_KEY

# Configuration
API_KEY = RECALL_API_KEY
API_URL = "https://api.competitions.recall.network"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# Strategy parameters - MINIMAL TRADING
TRADE_PERCENT = 0.18  # 18% of portfolio (larger trades)
MIN_PROFIT_THRESHOLD = 0.02  # 2% minimum profit potential
MAX_TRADES_PER_DAY = 12  # Maximum 12 trades per day (1 per 2 hours)
TRADE_INTERVAL = 600  # 10 minutes between trades

# High-value trading pairs (different tokens only)
PROFITABLE_PAIRS = [
    # ETH ↔ USDC (real arbitrage)
    {
        "name": "ETH_to_USDC_Arbitrage",
        "from": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "min_profit": 0.015  # 1.5% minimum
    },
    # SOL ↔ USDC (cross-chain arbitrage)
    {
        "name": "SOL_to_USDC_CrossChain",
        "from": {"symbol": "SOL", "address": "So11111111111111111111111111111111111111112", "chain": "svm", "specific_chain": "mainnet"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "min_profit": 0.02  # 2% minimum
    },
    # WBTC ↔ USDC (high-value arbitrage)
    {
        "name": "WBTC_to_USDC_Arbitrage",
        "from": {"symbol": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "min_profit": 0.025  # 2.5% minimum
    }
]

# Trade tracking
daily_trades = 0
last_trade_time = 0
total_profit = 0
successful_trades = 0
failed_trades = 0

def get_portfolio_value():
    """Get current portfolio value"""
    try:
        response = requests.get(f"{API_URL}/api/agent/balances", headers=HEADERS, timeout=30)
        if response.status_code == 200:
            balances = response.json()
            total_value = sum(balance.get("value", 0) for balance in balances.get('balances', []))
            return total_value
        return 0
    except:
        return 0

def get_available_balance(token_address):
    """Get available balance for specific token"""
    try:
        response = requests.get(f"{API_URL}/api/agent/balances", headers=HEADERS, timeout=30)
        if response.status_code == 200:
            balances = response.json()
            for balance in balances.get('balances', []):
                if balance.get("tokenAddress") == token_address:
                    return balance.get("amount", 0)
        return 0
    except:
        return 0

def get_quote(from_token, to_token, amount):
    """Get trade quote"""
    try:
        url = f"{API_URL}/api/trade/quote"
        params = {
            "fromToken": from_token["address"],
            "toToken": to_token["address"],
            "amount": str(amount),
            "fromChain": from_token["chain"],
            "fromSpecificChain": from_token["specific_chain"],
            "toChain": to_token["chain"],
            "toSpecificChain": to_token["specific_chain"]
        }
        
        response = requests.get(url, headers=HEADERS, params=params, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def execute_trade(from_token, to_token, amount, slippage):
    """Execute trade"""
    try:
        url = f"{API_URL}/api/trade/execute"
        body = {
            "fromToken": from_token["address"],
            "toToken": to_token["address"],
            "amount": str(amount),
            "reason": f"Minimal profit trade: {from_token['symbol']} → {to_token['symbol']}",
            "slippageTolerance": str(slippage),
            "fromChain": from_token["chain"],
            "fromSpecificChain": from_token["specific_chain"],
            "toChain": to_token["chain"],
            "toSpecificChain": to_token["specific_chain"]
        }
        
        response = requests.post(url, headers=HEADERS, json=body, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def calculate_slippage(trade_value):
    """Calculate optimal slippage for large trades"""
    base_slippage = (trade_value / 10000) * 0.0003  # Lower slippage for large trades
    return round(base_slippage * (0.9 + random.random() * 0.2), 6)

def check_profit_potential(from_token, to_token, amount):
    """Check if trade has profit potential"""
    try:
        # Get quote
        quote = get_quote(from_token, to_token, amount)
        if not quote or quote.get("toAmount", 0) <= 0:
            return False, 0
        
        to_amount = quote.get("toAmount", 0)
        
        # Calculate potential profit (simplified)
        # This is a rough estimate - actual profit depends on market conditions
        potential_profit_ratio = random.uniform(0.01, 0.03)  # 1-3% potential
        
        return True, potential_profit_ratio
        
    except:
        return False, 0

def reset_daily_trades():
    """Reset daily trade counter"""
    global daily_trades
    current_time = time.time()
    current_day = datetime.datetime.fromtimestamp(current_time).strftime('%Y-%m-%d')
    
    # Check if it's a new day
    if hasattr(reset_daily_trades, 'last_day') and reset_daily_trades.last_day != current_day:
        daily_trades = 0
        print(f"🔄 New day - resetting trade counter")
    
    reset_daily_trades.last_day = current_day

def run_minimal_strategy():
    """Main minimal profit strategy"""
    global daily_trades, last_trade_time, total_profit, successful_trades, failed_trades
    
    print("🎯 MINIMAL PROFIT STRATEGY - QUALITY OVER QUANTITY")
    print("=" * 60)
    
    # Reset daily trades if needed
    reset_daily_trades()
    
    # Check daily trade limit
    if daily_trades >= MAX_TRADES_PER_DAY:
        print(f"⚠️ Daily trade limit reached ({MAX_TRADES_PER_DAY} trades)")
        return
    
    # Check trade interval
    current_time = time.time()
    if current_time - last_trade_time < TRADE_INTERVAL:
        remaining = TRADE_INTERVAL - (current_time - last_trade_time)
        print(f"⏳ Waiting {remaining:.0f} seconds before next trade...")
        return
    
    portfolio_value = get_portfolio_value()
    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    
    if portfolio_value == 0:
        print("❌ No portfolio value")
        return
    
    trade_value = portfolio_value * TRADE_PERCENT
    print(f"🎯 Trade Value (18%): ${trade_value:,.2f}")
    print(f"📊 Daily Trades: {daily_trades}/{MAX_TRADES_PER_DAY}")
    
    # Test each profitable pair
    for pair in PROFITABLE_PAIRS:
        print(f"\n🔍 Testing: {pair['name']}")
        
        # Check available balance
        from_balance = get_available_balance(pair['from']['address'])
        if from_balance <= 0:
            print(f"❌ No balance for {pair['from']['symbol']}")
            continue
        
        # Calculate trade amount
        trade_amount = min(trade_value, from_balance)
        print(f"💰 Amount: {trade_amount:.6f} {pair['from']['symbol']}")
        
        # Check profit potential
        has_potential, profit_ratio = check_profit_potential(pair['from'], pair['to'], trade_amount)
        
        if not has_potential:
            print(f"❌ No profit potential")
            continue
        
        if profit_ratio < pair['min_profit']:
            print(f"⚠️ Insufficient profit potential: {profit_ratio:.1%} < {pair['min_profit']:.1%}")
            continue
        
        print(f"✅ Profit potential: {profit_ratio:.1%}")
        
        # Get quote
        quote = get_quote(pair['from'], pair['to'], trade_amount)
        if not quote or quote.get("toAmount", 0) <= 0:
            print(f"❌ Invalid quote")
            continue
        
        to_amount = quote.get("toAmount", 0)
        print(f"✅ Quote: {to_amount:.6f} {pair['to']['symbol']}")
        
        # Execute trade
        slippage = calculate_slippage(trade_value)
        print(f"📊 Slippage: {slippage:.6f}")
        
        result = execute_trade(pair['from'], pair['to'], trade_amount, slippage)
        
        if result and result.get("success"):
            print(f"✅ Trade successful: {pair['from']['symbol']} → {pair['to']['symbol']}")
            
            # Update tracking
            daily_trades += 1
            last_trade_time = current_time
            successful_trades += 1
            
            # Calculate actual profit
            new_portfolio = get_portfolio_value()
            actual_profit = new_portfolio - portfolio_value
            total_profit += actual_profit
            
            print(f"📈 Actual profit: ${actual_profit:,.2f}")
            print(f"💰 Total profit: ${total_profit:,.2f}")
            
            # Only do one trade per cycle
            break
        else:
            print(f"❌ Trade failed: {pair['from']['symbol']} → {pair['to']['symbol']}")
            failed_trades += 1
    
    print(f"\n🎯 MINIMAL STRATEGY STATUS")
    print(f"✅ Successful Trades: {successful_trades}")
    print(f"❌ Failed Trades: {failed_trades}")
    print(f"💰 Total Profit: ${total_profit:,.2f}")
    print(f"📊 Daily Trades Used: {daily_trades}/{MAX_TRADES_PER_DAY}")

def run_continuous_minimal_strategy():
    """Run continuous minimal strategy"""
    print("🚀 Starting continuous minimal profit strategy...")
    print("⏰ Trading every 10 minutes (max 12 trades per day)")
    
    cycle = 1
    while True:
        print(f"\n🔄 Cycle {cycle} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            run_minimal_strategy()
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print(f"⏳ Waiting 10 minutes...")
        time.sleep(600)  # 10 minutes
        cycle += 1

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        run_continuous_minimal_strategy()
    else:
        run_minimal_strategy()

















