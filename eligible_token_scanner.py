#!/usr/bin/env python3
"""
ELIGIBLE TOKEN SCANNER & AUTOMATIC TRADING SYSTEM
- Scans all eligible token pairs automatically
- Follows competition rules (25% portfolio, rate limits, eligibility)
- CoinGecko integration for price, volume, FDV data
- Automatic quote and execute with slippage calculation
- Rate limiting and risk management
"""

import requests
import datetime
import random
import time
import json
from itertools import permutations
from env_config import RECALL_API_KEY

# -----------------------------
# CONFIGURATION
# -----------------------------
API_KEY = RECALL_API_KEY
API_URL = "https://api.competitions.recall.network"
COINGECKO_API = "https://api.coingecko.com/api/v3"

# Competition rules
MAX_TRADE_PERCENT = 0.05  # 5% of portfolio (more conservative)
MIN_TRADE_PERCENT = 0.01  # 1% minimum
MIN_TRADE_AMOUNT = 0.000001
MIN_24H_VOLUME = 100000  # $100k
MIN_LIQUIDITY = 100000   # $100k
MIN_FDV = 1000000        # $1M

# Rate limiting
TRADE_RATE_LIMIT = 100   # trades per 60s
PRICE_RATE_LIMIT = 300   # queries per 60s
TRADE_INTERVAL = 60 / TRADE_RATE_LIMIT  # 0.6s
PRICE_INTERVAL = 60 / PRICE_RATE_LIMIT  # 0.2s

# Headers
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Rate limit trackers
last_trade_time = 0
last_price_query_time = 0
trade_count = 0
price_query_count = 0
rate_limit_reset_time = time.time()

# -----------------------------
# ELIGIBLE TOKENS LIST
# -----------------------------
ELIGIBLE_TOKENS = [
    # SVM Chain (Solana)
    {
        "coingecko_id": "solana",
        "address": "So11111111111111111111111111111111111111112",
        "symbol": "SOL",
        "decimals": 9,
        "chain": "svm",
        "specific_chain": "mainnet"
    },
    {
        "coingecko_id": "usd-coin",
        "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "symbol": "USDC",
        "decimals": 6,
        "chain": "svm",
        "specific_chain": "mainnet"
    },
    # EVM Chains
    {
        "coingecko_id": "ethereum",
        "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
        "symbol": "WETH",
        "decimals": 18,
        "chain": "evm",
        "specific_chain": "eth"
    },
    {
        "coingecko_id": "usd-coin",
        "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "symbol": "USDC",
        "decimals": 6,
        "chain": "evm",
        "specific_chain": "eth"
    },
    {
        "coingecko_id": "wrapped-bitcoin",
        "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
        "symbol": "WBTC",
        "decimals": 8,
        "chain": "evm",
        "specific_chain": "eth"
    },
    # Arbitrum
    {
        "coingecko_id": "usd-coin",
        "address": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
        "symbol": "USDC",
        "decimals": 6,
        "chain": "evm",
        "specific_chain": "arbitrum"
    },
    # Optimism
    {
        "coingecko_id": "usd-coin",
        "address": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",
        "symbol": "USDC",
        "decimals": 6,
        "chain": "evm",
        "specific_chain": "optimism"
    },
    # Base
    {
        "coingecko_id": "usd-coin",
        "address": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
        "symbol": "USDbC",
        "decimals": 6,
        "chain": "evm",
        "specific_chain": "base"
    },
    # Polygon
    {
        "coingecko_id": "ethereum",
        "address": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
        "symbol": "WETH",
        "decimals": 18,
        "chain": "evm",
        "specific_chain": "polygon"
    },
    {
        "coingecko_id": "usd-coin",
        "address": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
        "symbol": "USDC",
        "decimals": 6,
        "chain": "evm",
        "specific_chain": "polygon"
    }
]

# Token address to CoinGecko ID mapping
TOKEN_ADDRESS_MAP = {
    "So11111111111111111111111111111111111111112": "solana",
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "usd-coin",
    "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2": "ethereum",
    "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48": "usd-coin",
    "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599": "wrapped-bitcoin",
    "0xaf88d065e77c8cc2239327c5edb3a432268e5831": "usd-coin",
    "0x7f5c764cbc14f9669b88837ca1490cca17c31607": "usd-coin",
    "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA": "usd-coin",
    # Additional tokens from agent balances
    "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619": "ethereum",  # WETH on Polygon
    "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174": "usd-coin"   # USDC on Polygon
}

# -----------------------------
# RATE LIMITING FUNCTIONS
# -----------------------------
def check_rate_limits():
    """Check and enforce rate limits"""
    global last_trade_time, last_price_query_time, trade_count, price_query_count, rate_limit_reset_time
    
    current_time = time.time()
    
    # Reset counters every 60 seconds
    if current_time - rate_limit_reset_time >= 60:
        trade_count = 0
        price_query_count = 0
        rate_limit_reset_time = current_time
    
    # Check trade rate limit
    if trade_count >= TRADE_RATE_LIMIT:
        sleep_time = 60 - (current_time - rate_limit_reset_time)
        if sleep_time > 0:
            print(f"⚠️ Trade rate limit reached. Waiting {sleep_time:.1f}s...")
            time.sleep(sleep_time)
            trade_count = 0
            rate_limit_reset_time = time.time()
    
    # Check price query rate limit
    if price_query_count >= PRICE_RATE_LIMIT:
        sleep_time = 60 - (current_time - rate_limit_reset_time)
        if sleep_time > 0:
            print(f"⚠️ Price query rate limit reached. Waiting {sleep_time:.1f}s...")
            time.sleep(sleep_time)
            price_query_count = 0
            rate_limit_reset_time = time.time()

def enforce_trade_interval():
    """Enforce minimum interval between trades"""
    global last_trade_time
    current_time = time.time()
    if current_time - last_trade_time < TRADE_INTERVAL:
        sleep_time = TRADE_INTERVAL - (current_time - last_trade_time)
        time.sleep(sleep_time)
    last_trade_time = time.time()

def enforce_price_interval():
    """Enforce minimum interval between price queries"""
    global last_price_query_time
    current_time = time.time()
    if current_time - last_price_query_time < PRICE_INTERVAL:
        sleep_time = PRICE_INTERVAL - (current_time - last_price_query_time)
        time.sleep(sleep_time)
    last_price_query_time = time.time()

# -----------------------------
# AGENT BALANCE FUNCTIONS
# -----------------------------
def get_agent_balances():
    """Get current agent balances"""
    try:
        response = requests.get(f"{API_URL}/api/agent/balances", headers=HEADERS)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Failed to get balances: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting balances: {e}")
        return None

def get_portfolio_value():
    """Get total portfolio value"""
    balances = get_agent_balances()
    if balances and 'balances' in balances:
        total_value = sum(balance.get("value", 0) for balance in balances['balances'])
        return total_value
    return 0

def get_available_tokens():
    """Get tokens with available balance"""
    balances = get_agent_balances()
    available_tokens = []
    
    if balances and 'balances' in balances:
        for balance in balances['balances']:
            if balance.get("amount", 0) > 0:
                token_info = {
                    "address": balance.get("tokenAddress"),  # Fixed: use tokenAddress
                    "amount": balance.get("amount"),
                    "value": balance.get("value", 0),
                    "chain": balance.get("chain"),
                    "specific_chain": balance.get("specificChain")
                }
                available_tokens.append(token_info)
    
    return available_tokens

# -----------------------------
# COINGECKO FUNCTIONS
# -----------------------------
def get_token_data(token_ids):
    """Get token data from CoinGecko"""
    global price_query_count
    
    check_rate_limits()
    enforce_price_interval()
    
    try:
        url = f"{COINGECKO_API}/coins/markets"
        params = {
            "vs_currency": "usd",
            "ids": ",".join(token_ids),
            "order": "market_cap_desc",
            "per_page": 250,
            "page": 1,
            "sparkline": False,
            "locale": "en"
        }
        
        response = requests.get(url, params=params, timeout=10)
        price_query_count += 1
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ CoinGecko API error: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ Error fetching token data: {e}")
        return []

def filter_eligible_tokens(token_data):
    """Filter tokens based on competition rules"""
    eligible = []
    
    for token in token_data:
        try:
            total_volume = token.get('total_volume', 0)
            market_cap = token.get('market_cap', 0)
            
            # Check eligibility criteria
            if (total_volume >= MIN_24H_VOLUME and 
                market_cap >= MIN_FDV):
                eligible.append({
                    'id': token['id'],
                    'symbol': token['symbol'].upper(),
                    'name': token['name'],
                    'current_price': token['current_price'],
                    'total_volume': total_volume,
                    'market_cap': market_cap,
                    'price_change_24h': token.get('price_change_percentage_24h', 0)
                })
                print(f"✅ Eligible: {token['symbol']} - Volume: ${total_volume:,.0f}, MCap: ${market_cap:,.0f}")
            else:
                print(f"❌ Ineligible: {token['symbol']} - Volume: ${total_volume:,.0f}, MCap: ${market_cap:,.0f}")
                
        except Exception as e:
            print(f"❌ Error processing token {token.get('symbol', 'Unknown')}: {e}")
    
    return eligible

# -----------------------------
# TRADING FUNCTIONS
# -----------------------------
def calculate_trade_amount(portfolio_value, token_price, available_amount):
    """Calculate trade amount based on available balance and portfolio rules"""
    max_trade_value = portfolio_value * MAX_TRADE_PERCENT
    min_trade_value = portfolio_value * MIN_TRADE_PERCENT
    
    # Calculate max possible amount based on available balance
    max_possible_amount = available_amount * token_price
    
    # Use the smaller of max trade value or available balance
    trade_value = min(max_trade_value, max_possible_amount)
    
    # Ensure minimum trade value
    if trade_value < min_trade_value:
        trade_value = min_trade_value
    
    # Calculate token amount
    trade_amount = trade_value / token_price
    
    # Ensure minimum trade amount
    if trade_amount < MIN_TRADE_AMOUNT:
        trade_amount = MIN_TRADE_AMOUNT
    
    return trade_amount, trade_value

def calculate_slippage(trade_usd):
    """Calculate slippage based on competition formula"""
    base_slippage = (trade_usd / 10000) * 0.0005  # 0.05%
    actual_slippage = base_slippage * (0.9 + random.random() * 0.2)
    return round(actual_slippage, 6)

def get_quote(from_token, to_token, amount):
    """Get trade quote"""
    global price_query_count
    
    check_rate_limits()
    enforce_price_interval()
    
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
        price_query_count += 1
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Quote failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error getting quote: {e}")
        return None

def execute_trade(from_token, to_token, amount, slippage):
    """Execute trade"""
    global trade_count
    
    check_rate_limits()
    enforce_trade_interval()
    
    try:
        url = f"{API_URL}/api/trade/execute"
        body = {
            "fromToken": from_token["address"],
            "toToken": to_token["address"],
            "amount": str(amount),
            "reason": f"Eligible token scanner trade: {from_token['symbol']} → {to_token['symbol']}",
            "slippageTolerance": str(slippage),
            "fromChain": from_token["chain"],
            "fromSpecificChain": from_token["specific_chain"],
            "toChain": to_token["chain"],
            "toSpecificChain": to_token["specific_chain"]
        }
        
        response = requests.post(url, headers=HEADERS, json=body, timeout=30)
        trade_count += 1
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Trade failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error executing trade: {e}")
        return None

# -----------------------------
# MAIN SCANNING FUNCTION
# -----------------------------
def scan_and_trade():
    """Main function to scan eligible tokens and execute trades"""
    print("🚀 ELIGIBLE TOKEN SCANNER & AUTOMATIC TRADING SYSTEM")
    print("=" * 60)
    
    # Get portfolio value
    portfolio_value = get_portfolio_value()
    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    print(f"🎯 Max Trade Value (25%): ${portfolio_value * MAX_TRADE_PERCENT:,.2f}")
    
    if portfolio_value == 0:
        print("❌ No portfolio value found")
        return
    
    # Get available tokens
    available_tokens = get_available_tokens()
    print(f"📊 Available Tokens: {len(available_tokens)}")
    
    if not available_tokens:
        print("❌ No available tokens for trading")
        return
    
    # Get CoinGecko data for eligible tokens
    coingecko_ids = [token["coingecko_id"] for token in ELIGIBLE_TOKENS if "coingecko_id" in token]
    print(f"🔍 Fetching data for {len(coingecko_ids)} tokens from CoinGecko...")
    
    token_data = get_token_data(coingecko_ids)
    if not token_data:
        print("❌ Failed to get token data from CoinGecko")
        return
    
    # Filter eligible tokens
    eligible_tokens = filter_eligible_tokens(token_data)
    print(f"✅ Eligible Tokens: {len(eligible_tokens)}")
    
    if len(eligible_tokens) < 2:
        print("❌ Need at least 2 eligible tokens for trading")
        return
    
    # Match available tokens with eligible tokens
    successful_trades = 0
    failed_trades = 0
    
    # Create trading pairs from available tokens
    available_pairs = list(permutations(available_tokens, 2))
    print(f"🔄 Generated {len(available_pairs)} available token pairs")
    
    for from_available, to_available in available_pairs:
        # Get CoinGecko ID for from token
        from_coingecko_id = TOKEN_ADDRESS_MAP.get(from_available["address"])
        to_coingecko_id = TOKEN_ADDRESS_MAP.get(to_available["address"])
        
        if not from_coingecko_id or not to_coingecko_id:
            print(f"⚠️ No CoinGecko mapping for token pair")
            continue
        
        # Find eligible token data
        from_eligible = None
        to_eligible = None
        
        for token in eligible_tokens:
            if token["id"] == from_coingecko_id:
                from_eligible = token
            if token["id"] == to_coingecko_id:
                to_eligible = token
        
        if not from_eligible or not to_eligible:
            print(f"⚠️ Token not eligible for trading")
            continue
        
        # Find token config
        from_token_config = None
        to_token_config = None
        
        for token in ELIGIBLE_TOKENS:
            if token["address"] == from_available["address"]:
                from_token_config = token
            if token["address"] == to_available["address"]:
                to_token_config = token
        
        if not from_token_config or not to_token_config:
            print(f"⚠️ Token config not found")
            continue
        
        # Calculate trade amount based on available balance
        trade_amount, trade_value = calculate_trade_amount(portfolio_value, from_eligible["current_price"], from_available["amount"])
        
        # Check if we have enough balance
        if trade_amount > from_available["amount"]:
            print(f"⚠️ Insufficient balance for {from_eligible['symbol']}: need {trade_amount:.6f}, have {from_available['amount']:.6f}")
            continue
        
        print(f"\n🔄 Trading: {from_eligible['symbol']} → {to_eligible['symbol']}")
        print(f"💰 Amount: {trade_amount:.6f} {from_eligible['symbol']}")
        print(f"💵 Value: ${trade_value:,.2f}")
        print(f"📊 Available: {from_available['amount']:.6f} {from_eligible['symbol']}")
        
        # Calculate slippage
        slippage = calculate_slippage(trade_value)
        print(f"📊 Slippage: {slippage:.6f}")
        
        # Get quote
        quote = get_quote(from_token_config, to_token_config, trade_amount)
        if not quote or quote.get("toAmount", 0) <= 0:
            print(f"❌ Invalid quote for {from_eligible['symbol']} → {to_eligible['symbol']}")
            failed_trades += 1
            continue
        
        print(f"✅ Quote: {quote.get('toAmount', 0):.6f} {to_eligible['symbol']}")
        
        # Execute trade
        result = execute_trade(from_token_config, to_token_config, trade_amount, slippage)
        if result and result.get("success"):
            print(f"✅ Trade successful: {from_eligible['symbol']} → {to_eligible['symbol']}")
            successful_trades += 1
            
            # Update portfolio value
            new_portfolio_value = get_portfolio_value()
            profit = new_portfolio_value - portfolio_value
            print(f"📈 Portfolio change: ${profit:,.2f}")
            portfolio_value = new_portfolio_value
        else:
            print(f"❌ Trade failed: {from_eligible['symbol']} → {to_eligible['symbol']}")
            failed_trades += 1
        
        # Small delay between trades
        time.sleep(1)
    
    print(f"\n🎯 SCANNING COMPLETE")
    print(f"✅ Successful Trades: {successful_trades}")
    print(f"❌ Failed Trades: {failed_trades}")
    print(f"💰 Final Portfolio: ${portfolio_value:,.2f}")

# -----------------------------
# CONTINUOUS SCANNING
# -----------------------------
def run_continuous_scanner():
    """Run continuous scanning with intervals"""
    print("🔄 Starting continuous eligible token scanner...")
    print("⏰ Scanning every 5 minutes")
    
    cycle = 1
    while True:
        print(f"\n🔄 Cycle {cycle} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        try:
            scan_and_trade()
        except Exception as e:
            print(f"❌ Error in scanning cycle: {e}")
        
        print(f"⏳ Waiting 5 minutes before next scan...")
        time.sleep(300)  # 5 minutes
        cycle += 1

# -----------------------------
# MAIN EXECUTION
# -----------------------------
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        run_continuous_scanner()
    else:
        scan_and_trade()
