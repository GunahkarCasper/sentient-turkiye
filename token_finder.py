#!/usr/bin/env python3
"""
TOKEN FINDER - ELIGIBLE TOKEN DISCOVERY
- Scans CoinGecko for eligible tokens
- Filters by volume, FDV, liquidity
- Adds new tokens to trading strategy
- Cross-chain arbitrage opportunities
"""

import requests
import time
import json
from env_config import RECALL_API_KEY

# Configuration
COINGECKO_API = "https://api.coingecko.com/api/v3"
RECALL_API = "https://api.competitions.recall.network"
HEADERS = {"Authorization": f"Bearer {RECALL_API_KEY}"}

# Filter criteria
MIN_24H_VOLUME = 100000  # $100k
MIN_FDV = 1000000        # $1M
MIN_LIQUIDITY = 100000   # $100k

# Supported chains
SUPPORTED_CHAINS = {
    "ethereum": "eth",
    "polygon": "polygon", 
    "arbitrum": "arbitrum",
    "optimism": "optimism",
    "base": "base",
    "avalanche": "avalanche",
    "linea": "linea",
    "solana": "mainnet"
}

def get_top_tokens():
    """Get top 100 tokens from CoinGecko"""
    try:
        url = f"{COINGECKO_API}/coins/markets"
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 100,
            "page": 1,
            "sparkline": False
        }
        
        response = requests.get(url, params=params, timeout=30)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        print(f"❌ Error fetching top tokens: {e}")
        return []

def get_token_details(token_id):
    """Get detailed token information"""
    try:
        url = f"{COINGECKO_API}/coins/{token_id}"
        params = {
            "localization": False,
            "tickers": False,
            "market_data": True,
            "community_data": False,
            "developer_data": False
        }
        
        response = requests.get(url, params=params, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"❌ Error fetching token details: {e}")
        return None

def filter_eligible_tokens(tokens):
    """Filter tokens by eligibility criteria"""
    eligible = []
    
    for token in tokens:
        try:
            # Get detailed info
            details = get_token_details(token['id'])
            if not details:
                continue
                
            market_data = details.get('market_data', {})
            
            # Check criteria
            volume_24h = market_data.get('total_volume', {}).get('usd', 0)
            market_cap = market_data.get('market_cap', {}).get('usd', 0)
            
            if (volume_24h >= MIN_24H_VOLUME and 
                market_cap >= MIN_FDV):
                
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
                    eligible.append({
                        "id": token['id'],
                        "symbol": token['symbol'].upper(),
                        "name": token['name'],
                        "current_price": token['current_price'],
                        "volume_24h": volume_24h,
                        "market_cap": market_cap,
                        "platforms": supported_platforms
                    })
                    
            time.sleep(0.5)  # Rate limiting
            
        except Exception as e:
            print(f"❌ Error processing {token['id']}: {e}")
            continue
    
    return eligible

def get_agent_balances():
    """Get current agent balances"""
    try:
        response = requests.get(f"{RECALL_API}/api/agent/balances", headers=HEADERS)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"❌ Error fetching balances: {e}")
        return None

def find_arbitrage_opportunities(eligible_tokens, agent_balances):
    """Find arbitrage opportunities between chains"""
    opportunities = []
    
    # Get agent token addresses
    agent_tokens = {}
    if agent_balances and 'balances' in agent_balances:
        for balance in agent_balances['balances']:
            token_address = balance.get('tokenAddress')
            if token_address:
                agent_tokens[token_address] = balance
    
    # Find cross-chain opportunities
    for token in eligible_tokens:
        if len(token['platforms']) > 1:
            # Multiple chains available - potential arbitrage
            for i, platform1 in enumerate(token['platforms']):
                for j, platform2 in enumerate(token['platforms']):
                    if i != j:
                        # Check if we have balance on one chain
                        if platform1['contract'] in agent_tokens:
                            opportunities.append({
                                "token": token,
                                "from_platform": platform1,
                                "to_platform": platform2,
                                "type": "cross_chain_arbitrage"
                            })
    
    return opportunities

def main():
    """Main token discovery process"""
    print("🔍 TOKEN FINDER - ELIGIBLE TOKEN DISCOVERY")
    print("=" * 60)
    
    # Get top tokens
    print("📊 Fetching top 100 tokens from CoinGecko...")
    top_tokens = get_top_tokens()
    print(f"✅ Found {len(top_tokens)} top tokens")
    
    # Filter eligible tokens
    print("🔍 Filtering eligible tokens...")
    eligible_tokens = filter_eligible_tokens(top_tokens)
    print(f"✅ Found {len(eligible_tokens)} eligible tokens")
    
    # Get agent balances
    print("💰 Fetching agent balances...")
    agent_balances = get_agent_balances()
    
    # Find arbitrage opportunities
    print("🎯 Finding arbitrage opportunities...")
    opportunities = find_arbitrage_opportunities(eligible_tokens, agent_balances)
    print(f"✅ Found {len(opportunities)} arbitrage opportunities")
    
    # Display results
    print("\n📋 ELIGIBLE TOKENS:")
    print("-" * 40)
    for token in eligible_tokens[:10]:  # Show first 10
        print(f"🪙 {token['symbol']} ({token['name']})")
        print(f"   💰 Price: ${token['current_price']:,.4f}")
        print(f"   📊 Volume: ${token['volume_24h']:,.0f}")
        print(f"   🏢 Market Cap: ${token['market_cap']:,.0f}")
        print(f"   ⛓️  Chains: {len(token['platforms'])}")
        for platform in token['platforms']:
            print(f"      - {platform['platform_name']}: {platform['contract'][:20]}...")
        print()
    
    print("\n🎯 ARBITRAGE OPPORTUNITIES:")
    print("-" * 40)
    for opp in opportunities[:5]:  # Show first 5
        token = opp['token']
        from_plat = opp['from_platform']
        to_plat = opp['to_platform']
        print(f"🔄 {token['symbol']}: {from_plat['platform_name']} → {to_plat['platform_name']}")
        print(f"   💰 Price: ${token['current_price']:,.4f}")
        print(f"   📊 Volume: ${token['volume_24h']:,.0f}")
        print()
    
    # Save results
    results = {
        "eligible_tokens": eligible_tokens,
        "arbitrage_opportunities": opportunities,
        "timestamp": time.time()
    }
    
    with open("token_discovery_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"💾 Results saved to token_discovery_results.json")
    print(f"🎯 Total eligible tokens: {len(eligible_tokens)}")
    print(f"🔄 Total arbitrage opportunities: {len(opportunities)}")

if __name__ == "__main__":
    main()

