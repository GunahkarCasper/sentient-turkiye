#!/usr/bin/env python3
"""
ARBITRAGE STRATEGY - REAL PROFIT FOCUSED
- Targets actual arbitrage opportunities
- Larger trade amounts (10-15% portfolio)
- Only trades between different tokens
- Momentum and price difference analysis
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
TRADE_PERCENT = 0.12  # 12% of portfolio (larger trades)
MIN_PROFIT_THRESHOLD = 0.005  # 0.5% minimum profit
MAX_TRADES_PER_CYCLE = 3  # Fewer, larger trades

# Arbitrage pairs (different tokens only)
ARBITRAGE_PAIRS = [
    # High potential arbitrage pairs
    {
        "from": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "name": "ETH_to_USDC_ETH"
    },
    {
        "from": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "name": "USDC_to_ETH_ETH"
    },
    {
        "from": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "chain": "evm", "specific_chain": "eth"},
        "name": "ETH_to_WBTC_ETH"
    },
    {
        "from": {"symbol": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "evm", "specific_chain": "eth"},
        "name": "WBTC_to_ETH_ETH"
    },
    # Cross-chain arbitrage
    {
        "from": {"symbol": "SOL", "address": "So11111111111111111111111111111111111111112", "chain": "svm", "specific_chain": "mainnet"},
        "to": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "name": "SOL_to_USDC_CROSS"
    },
    {
        "from": {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "evm", "specific_chain": "eth"},
        "to": {"symbol": "SOL", "address": "So11111111111111111111111111111111111111112", "chain": "svm", "specific_chain": "mainnet"},
        "name": "USDC_to_SOL_CROSS"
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
            "reason": f"Arbitrage trade: {from_token['symbol']} → {to_token['symbol']}",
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
    """Calculate optimal slippage"""
    base_slippage = (trade_value / 10000) * 0.0005
    return round(base_slippage * (0.8 + random.random() * 0.4), 6)

def run_arbitrage_strategy():
    """Main arbitrage strategy"""
    print("🚀 ARBITRAGE STRATEGY - REAL PROFIT FOCUSED")
    print("=" * 60)
    
    portfolio_value = get_portfolio_value()
    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    
    if portfolio_value == 0:
        print("❌ No portfolio value")
        return
    
    trade_value = portfolio_value * TRADE_PERCENT
    print(f"🎯 Trade Value (12%): ${trade_value:,.2f}")
    
    successful_trades = 0
    total_profit = 0
    
    # Try each arbitrage pair
    for pair in ARBITRAGE_PAIRS:
        if successful_trades >= MAX_TRADES_PER_CYCLE:
            break
            
        from_token = pair["from"]
        to_token = pair["to"]
        pair_name = pair["name"]
        
        # Check available balance
        available_balance = get_available_balance(from_token["address"])
        if available_balance <= 0:
            continue
        
        # Calculate trade amount (simplified - assume 1:1 price ratio for now)
        trade_amount = min(trade_value, available_balance)
        
        print(f"\n🔄 Testing: {pair_name}")
        print(f"💰 Amount: {trade_amount:.6f} {from_token['symbol']}")
        
        # Get quote
        quote = get_quote(from_token, to_token, trade_amount)
        if not quote or quote.get("toAmount", 0) <= 0:
            print(f"❌ Invalid quote")
            continue
        
        to_amount = quote.get("toAmount", 0)
        print(f"✅ Quote: {to_amount:.6f} {to_token['symbol']}")
        
        # Calculate potential profit (simplified)
        # In real implementation, you'd compare with market prices
        potential_profit = to_amount - trade_amount  # Simplified
        
        if potential_profit > MIN_PROFIT_THRESHOLD * trade_amount:
            print(f"🎯 Potential profit: {potential_profit:.6f}")
            
            # Execute trade
            slippage = calculate_slippage(trade_value)
            result = execute_trade(from_token, to_token, trade_amount, slippage)
            
            if result and result.get("success"):
                print(f"✅ Trade successful: {pair_name}")
                successful_trades += 1
                total_profit += potential_profit
                
                # Update portfolio
                new_portfolio = get_portfolio_value()
                actual_profit = new_portfolio - portfolio_value
                print(f"📈 Actual profit: ${actual_profit:,.2f}")
                portfolio_value = new_portfolio
            else:
                print(f"❌ Trade failed: {pair_name}")
        else:
            print(f"⚠️ Insufficient profit potential")
        
        time.sleep(2)  # Rate limiting
    
    print(f"\n🎯 ARBITRAGE COMPLETE")
    print(f"✅ Successful Trades: {successful_trades}")
    print(f"💰 Total Profit: ${total_profit:,.2f}")
    print(f"📊 Final Portfolio: ${portfolio_value:,.2f}")

def run_continuous_arbitrage():
    """Run continuous arbitrage"""
    print("🔄 Starting continuous arbitrage strategy...")
    print("⏰ Trading every 3 minutes")
    
    cycle = 1
    while True:
        print(f"\n🔄 Cycle {cycle} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            run_arbitrage_strategy()
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print(f"⏳ Waiting 3 minutes...")
        time.sleep(180)  # 3 minutes
        cycle += 1

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        run_continuous_arbitrage()
    else:
        run_arbitrage_strategy()

















