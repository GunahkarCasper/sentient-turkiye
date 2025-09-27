#!/usr/bin/env python3
"""
MEME COIN STRATEGY - ENTIRE MARKET SCANNING
- Scans entire market (not just top 100)
- Includes meme coins and trending tokens
- Cross-chain arbitrage opportunities
- Dynamic trade amounts based on volatility
"""

import requests
import time
import random
import datetime
import json
from env_config import RECALL_API_KEY

# Configuration
COINGECKO_API = "https://api.coingecko.com/api/v3"
RECALL_API = "https://api.competitions.recall.network"
HEADERS = {"Authorization": f"Bearer {RECALL_API_KEY}"}

# Strategy parameters
TRADE_PERCENT = 0.08  # 8% of portfolio (conservative)
MIN_VOLUME = 50000    # $50k minimum volume
MIN_MCAP = 100000     # $100k minimum market cap
MAX_TRADES_PER_CYCLE = 5

# Supported chains
SUPPORTED_CHAINS = {
    "ethereum": "eth",
    "polygon": "polygon", 
    "arbitrum": "arbitrum",
    "optimism": "optimism",
    "base": "base",
    "avalanche": "avalanche",
    "linea": "linea",
    "solana": "mainnet",
    "bsc": "bsc"
}

def get_all_tokens():
    """Get all tokens from CoinGecko (not just top 100)"""
    all_tokens = []
    
    # Get multiple pages to cover more tokens
    for page in range(1, 11):  # Get first 10 pages (1000 tokens)
        try:
            url = f"{COINGECKO_API}/coins/markets"
            params = {
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": 100,
                "page": page,
                "sparkline": False
            }
            
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                tokens = response.json()
                all_tokens.extend(tokens)
                print(f"📊 Fetched page {page}: {len(tokens)} tokens")
            else:
                print(f"❌ Failed to fetch page {page}")
                
            time.sleep(1)  # Rate limiting
            
        except Exception as e:
            print(f"❌ Error fetching page {page}: {e}")
            continue
    
    return all_tokens

def get_trending_tokens():
    """Get trending tokens (often include meme coins)"""
    try:
        url = f"{COINGECKO_API}/search/trending"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            trending = response.json()
            return trending.get('coins', [])
        return []
    except Exception as e:
        print(f"❌ Error fetching trending tokens: {e}")
        return []

def get_token_details(token_id):
    """Get detailed token information"""
    try:
        url = f"{COINGECKO_API}/coins/{token_id}"
        params = {
            "localization": False,
            "tickers": False,
            "market_data": True,
            "community_data": True,
            "developer_data": False
        }
        
        response = requests.get(url, params=params, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"❌ Error fetching token details: {e}")
        return None

def is_meme_coin(token_data):
    """Check if token is likely a meme coin"""
    if not token_data:
        return False
    
    # Check for meme coin indicators
    name = token_data.get('name', '').lower()
    symbol = token_data.get('symbol', '').lower()
    description = token_data.get('description', {}).get('en', '').lower()
    
    meme_keywords = [
        'dog', 'cat', 'moon', 'inu', 'shib', 'pepe', 'wojak', 'doge',
        'floki', 'baby', 'safe', 'rocket', 'elon', 'musk', 'chad',
        'based', 'ape', 'diamond', 'hands', 'hodl', 'lambo', 'moon',
        'pump', 'fomo', 'yolo', 'meme', 'funny', 'joke', 'mooning'
    ]
    
    # Check name and symbol
    for keyword in meme_keywords:
        if keyword in name or keyword in symbol:
            return True
    
    # Check description
    for keyword in meme_keywords:
        if keyword in description:
            return True
    
    return False

def filter_eligible_tokens(tokens, trending_tokens):
    """Filter tokens by eligibility criteria"""
    eligible = []
    
    # Add trending tokens to the list
    for trending in trending_tokens:
        coin = trending.get('item', {})
        if coin:
            tokens.append({
                'id': coin.get('id'),
                'symbol': coin.get('symbol', '').upper(),
                'name': coin.get('name'),
                'current_price': coin.get('price_btc', 0) * 45000,  # Approximate BTC price
                'market_cap': coin.get('market_cap_rank', 0),
                'total_volume': coin.get('volume_24h', 0)
            })
    
    print(f"🔍 Analyzing {len(tokens)} tokens...")
    
    for i, token in enumerate(tokens):
        try:
            if i % 50 == 0:
                print(f"📊 Progress: {i}/{len(tokens)} tokens analyzed")
            
            # Get detailed info
            details = get_token_details(token['id'])
            if not details:
                continue
                
            market_data = details.get('market_data', {})
            
            # Check criteria
            volume_24h = market_data.get('total_volume', {}).get('usd', 0)
            market_cap = market_data.get('market_cap', {}).get('usd', 0)
            
            if (volume_24h >= MIN_VOLUME and 
                market_cap >= MIN_MCAP):
                
                # Check if token has contracts on supported chains
                platforms = details.get('platforms', {})
                supported_platforms = []
                
                for platform, contract in platforms.items():
                    if platform in SUPPORTED_CHAINS and contract:
                        supported_platforms.append({
                            "chain": SUPPORTED_CHAINS[platform],
                            "contract": contract,
                            "platform_name": platform
                        })
                
                if supported_platforms:
                    is_meme = is_meme_coin(details)
                    
                    eligible.append({
                        "id": token['id'],
                        "symbol": token['symbol'].upper(),
                        "name": token['name'],
                        "current_price": token['current_price'],
                        "volume_24h": volume_24h,
                        "market_cap": market_cap,
                        "platforms": supported_platforms,
                        "is_meme_coin": is_meme,
                        "trending": token.get('trending', False)
                    })
                    
            time.sleep(0.5)  # Rate limiting
            
        except Exception as e:
            print(f"❌ Error processing {token.get('id', 'unknown')}: {e}")
            continue
    
    return eligible

def get_portfolio_value():
    """Get current portfolio value"""
    try:
        response = requests.get(f"{RECALL_API}/api/agent/balances", headers=HEADERS)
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
        response = requests.get(f"{RECALL_API}/api/agent/balances", headers=HEADERS)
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
        url = f"{RECALL_API}/api/trade/quote"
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
        url = f"{RECALL_API}/api/trade/execute"
        body = {
            "fromToken": from_token["address"],
            "toToken": to_token["address"],
            "amount": str(amount),
            "reason": f"Meme coin trade: {from_token['symbol']} → {to_token['symbol']}",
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

def calculate_slippage(trade_value, is_meme_coin=False):
    """Calculate optimal slippage"""
    base_slippage = (trade_value / 10000) * 0.0005
    
    # Higher slippage for meme coins due to volatility
    if is_meme_coin:
        base_slippage *= 2.0
    
    return round(base_slippage * (0.8 + random.random() * 0.4), 6)

def run_meme_coin_strategy():
    """Main meme coin strategy"""
    print("🚀 MEME COIN STRATEGY - ENTIRE MARKET SCANNING")
    print("=" * 60)
    
    portfolio_value = get_portfolio_value()
    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    
    if portfolio_value == 0:
        print("❌ No portfolio value")
        return
    
    trade_value = portfolio_value * TRADE_PERCENT
    print(f"🎯 Trade Value (8%): ${trade_value:,.2f}")
    
    # Get all tokens and trending tokens
    print("📊 Fetching all tokens from CoinGecko...")
    all_tokens = get_all_tokens()
    print(f"✅ Found {len(all_tokens)} tokens")
    
    print("🔥 Fetching trending tokens...")
    trending_tokens = get_trending_tokens()
    print(f"✅ Found {len(trending_tokens)} trending tokens")
    
    # Filter eligible tokens
    print("🔍 Filtering eligible tokens...")
    eligible_tokens = filter_eligible_tokens(all_tokens, trending_tokens)
    print(f"✅ Found {len(eligible_tokens)} eligible tokens")
    
    # Separate meme coins and regular tokens
    meme_coins = [t for t in eligible_tokens if t['is_meme_coin']]
    regular_tokens = [t for t in eligible_tokens if not t['is_meme_coin']]
    
    print(f"🪙 Meme coins: {len(meme_coins)}")
    print(f"🪙 Regular tokens: {len(regular_tokens)}")
    
    # Display top meme coins
    print("\n🔥 TOP MEME COINS:")
    print("-" * 40)
    for token in meme_coins[:10]:
        print(f"🪙 {token['symbol']} ({token['name']})")
        print(f"   💰 Price: ${token['current_price']:,.6f}")
        print(f"   📊 Volume: ${token['volume_24h']:,.0f}")
        print(f"   🏢 Market Cap: ${token['market_cap']:,.0f}")
        print(f"   ⛓️  Chains: {len(token['platforms'])}")
        print()
    
    # Execute trades
    successful_trades = 0
    total_profit = 0
    
    # Prioritize meme coins for higher volatility
    trading_tokens = meme_coins + regular_tokens
    
    for token in trading_tokens:
        if successful_trades >= MAX_TRADES_PER_CYCLE:
            break
            
        # Check if we have USDC to trade from
        usdc_balance = get_available_balance("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")  # ETH USDC
        if usdc_balance <= 0:
            continue
        
        # Calculate trade amount
        trade_amount = min(trade_value, usdc_balance)
        
        # Find best platform for this token
        if token['platforms']:
            best_platform = token['platforms'][0]  # Use first available platform
            
            print(f"\n🔄 Trading: USDC → {token['symbol']}")
            print(f"💰 Amount: {trade_amount:.6f} USDC")
            print(f"💵 Value: ${trade_amount:,.2f}")
            print(f"🪙 Token: {token['symbol']} ({'MEME' if token['is_meme_coin'] else 'REGULAR'})")
            
            # Create token objects for trading
            from_token = {
                "symbol": "USDC",
                "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
                "chain": "evm",
                "specific_chain": "eth"
            }
            
            to_token = {
                "symbol": token['symbol'],
                "address": best_platform['contract'],
                "chain": best_platform['chain'],
                "specific_chain": best_platform['platform_name']
            }
            
            # Get quote
            quote = get_quote(from_token, to_token, trade_amount)
            if not quote or quote.get("toAmount", 0) <= 0:
                print(f"❌ Invalid quote")
                continue
            
            to_amount = quote.get("toAmount", 0)
            print(f"✅ Quote: {to_amount:.6f} {token['symbol']}")
            
            # Execute trade
            slippage = calculate_slippage(trade_amount, token['is_meme_coin'])
            result = execute_trade(from_token, to_token, trade_amount, slippage)
            
            if result and result.get("success"):
                print(f"✅ Trade successful: USDC → {token['symbol']}")
                successful_trades += 1
                
                # Update portfolio
                new_portfolio = get_portfolio_value()
                actual_profit = new_portfolio - portfolio_value
                print(f"📈 Actual profit: ${actual_profit:,.2f}")
                portfolio_value = new_portfolio
                total_profit += actual_profit
            else:
                print(f"❌ Trade failed: USDC → {token['symbol']}")
            
            time.sleep(2)  # Rate limiting
    
    print(f"\n🎯 MEME COIN STRATEGY COMPLETE")
    print(f"✅ Successful Trades: {successful_trades}")
    print(f"💰 Total Profit: ${total_profit:,.2f}")
    print(f"📊 Final Portfolio: ${portfolio_value:,.2f}")
    
    # Save results
    results = {
        "eligible_tokens": eligible_tokens,
        "meme_coins": meme_coins,
        "regular_tokens": regular_tokens,
        "successful_trades": successful_trades,
        "total_profit": total_profit,
        "timestamp": time.time()
    }
    
    with open("meme_coin_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"💾 Results saved to meme_coin_results.json")

def run_continuous_meme_strategy():
    """Run continuous meme coin strategy"""
    print("🚀 Starting continuous meme coin strategy...")
    print("⏰ Trading every 5 minutes")
    
    cycle = 1
    while True:
        print(f"\n🔄 Cycle {cycle} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            run_meme_coin_strategy()
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print(f"⏳ Waiting 5 minutes...")
        time.sleep(300)  # 5 minutes
        cycle += 1

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        run_continuous_meme_strategy()
    else:
        run_meme_coin_strategy()

















