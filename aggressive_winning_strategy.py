#!/usr/bin/env python3
"""
AGGRESSIVE WINNING STRATEGY - MAXIMUM PROFIT FOCUSED
- Maximum trade amounts (20-25% portfolio)
- Quick profit taking
- Focus on high-value tokens
- Aggressive risk management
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

# Strategy parameters
TRADE_PERCENT = 0.22  # 22% of portfolio (maximum allowed)
PROFIT_TARGET = 0.01  # 1% profit target
MAX_TRADES_PER_CYCLE = 1  # Single large trade
STOP_LOSS = 0.005  # 0.5% stop loss

# High-value trading pairs
AGGRESSIVE_PAIRS = [
    # ETH aggressive trades
    {
        "from": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "name": "ETH_AGGRESSIVE_SELL"
    },
    {
        "from": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "name": "ETH_AGGRESSIVE_BUY"
    },
    # SOL aggressive trades
    {
        "from": {"symbol": "SOL", "address": "So11111111111111111111111111111111111111112", "chain": "svm", "specific_chain": "mainnet"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "name": "SOL_AGGRESSIVE_SELL"
    },
    {
        "from": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "SOL", "address": "So11111111111111111111111111111111111111112", "chain": "svm", "specific_chain": "mainnet"},
        "name": "SOL_AGGRESSIVE_BUY"
    },
    # WBTC aggressive trades
    {
        "from": {"symbol": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "name": "WBTC_AGGRESSIVE_SELL"
    },
    {
        "from": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "chain": "evm", "specific_chain": "eth"},
        "name": "WBTC_AGGRESSIVE_BUY"
    }
]

def get_portfolio_value():
    """Get current portfolio value"""
    try:
        response = requests.get(f"{API_URL}/api/agent/balances", headers=HEADERS)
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
        response = requests.get(f"{API_URL}/api/agent/balances", headers=HEADERS)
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
            "reason": f"Aggressive trade: {from_token['symbol']} → {to_token['symbol']}",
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
    """Calculate optimal slippage for aggressive trades"""
    base_slippage = (trade_value / 10000) * 0.0005
    return round(base_slippage * (0.6 + random.random() * 0.8), 6)

def run_aggressive_strategy():
    """Main aggressive strategy"""
    print("🎯 AGGRESSIVE WINNING STRATEGY - MAXIMUM PROFIT FOCUSED")
    print("=" * 60)
    
    portfolio_value = get_portfolio_value()
    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    
    if portfolio_value == 0:
        print("❌ No portfolio value")
        return
    
    trade_value = portfolio_value * TRADE_PERCENT
    print(f"🎯 Trade Value (22%): ${trade_value:,.2f}")
    
    successful_trades = 0
    total_profit = 0
    
    # Execute single aggressive trade
    for pair in AGGRESSIVE_PAIRS:
        if successful_trades >= MAX_TRADES_PER_CYCLE:
            break
            
        from_token = pair["from"]
        to_token = pair["to"]
        pair_name = pair["name"]
        
        # Check available balance
        available_balance = get_available_balance(from_token["address"])
        if available_balance <= 0:
            continue
        
        # Calculate trade amount
        trade_amount = min(trade_value, available_balance)
        
        print(f"\n🎯 Aggressive Trade: {pair_name}")
        print(f"💰 Amount: {trade_amount:.6f} {from_token['symbol']}")
        print(f"💵 Value: ${trade_value:,.2f}")
        
        # Get quote
        quote = get_quote(from_token, to_token, trade_amount)
        if not quote or quote.get("toAmount", 0) <= 0:
            print(f"❌ Invalid quote")
            continue
        
        to_amount = quote.get("toAmount", 0)
        print(f"✅ Quote: {to_amount:.6f} {to_token['symbol']}")
        
        # Execute aggressive trade
        slippage = calculate_slippage(trade_value)
        result = execute_trade(from_token, to_token, trade_amount, slippage)
        
        if result and result.get("success"):
            print(f"✅ Aggressive trade successful: {pair_name}")
            successful_trades += 1
            
            # Update portfolio
            new_portfolio = get_portfolio_value()
            actual_profit = new_portfolio - portfolio_value
            print(f"📈 Actual profit: ${actual_profit:,.2f}")
            portfolio_value = new_portfolio
            total_profit += actual_profit
            
            # Check profit target
            if actual_profit >= trade_value * PROFIT_TARGET:
                print(f"🎯 Profit target reached!")
                break
        else:
            print(f"❌ Aggressive trade failed: {pair_name}")
        
        time.sleep(2)  # Rate limiting
    
    print(f"\n🎯 AGGRESSIVE COMPLETE")
    print(f"✅ Successful Trades: {successful_trades}")
    print(f"💰 Total Profit: ${total_profit:,.2f}")
    print(f"📊 Final Portfolio: ${portfolio_value:,.2f}")

def run_continuous_aggressive():
    """Run continuous aggressive strategy"""
    print("🎯 Starting continuous aggressive strategy...")
    print("⏰ Trading every 1 minute")
    
    cycle = 1
    while True:
        print(f"\n🎯 Cycle {cycle} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            run_aggressive_strategy()
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print(f"⏳ Waiting 1 minute...")
        time.sleep(60)  # 1 minute
        cycle += 1

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        run_continuous_aggressive()
    else:
        run_aggressive_strategy()

















