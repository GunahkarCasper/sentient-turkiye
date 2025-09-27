#!/usr/bin/env python3
"""
DEBUG TOKEN CHECK - Token adreslerini ve chain bilgilerini kontrol et
"""

import requests
import json
from env_config import RECALL_API_KEY

def check_agent_balances():
    """Agent bakiyelerini detaylı kontrol et"""
    print("🔍 AGENT BALANCES DEBUG")
    print("=" * 50)
    
    api_url = "https://api.competitions.recall.network/api/agent/balances"
    headers = {"Authorization": f"Bearer {RECALL_API_KEY}"}
    
    try:
        response = requests.get(api_url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            balances = data.get("balances", [])
            
            print(f"✅ API Response Status: {response.status_code}")
            print(f"📊 Total Balances: {len(balances)}")
            print()
            
            for i, balance in enumerate(balances):
                print(f"🔸 Balance {i+1}:")
                print(f"  - Symbol: {balance.get('symbol', 'N/A')}")
                print(f"  - Token Address: {balance.get('tokenAddress', 'N/A')}")
                print(f"  - Amount: {balance.get('amount', 'N/A')}")
                print(f"  - Chain: {balance.get('chain', 'N/A')}")
                print(f"  - Specific Chain: {balance.get('specificChain', 'N/A')}")
                print(f"  - Value: ${balance.get('value', 'N/A')}")
                print()
                
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_successful_trade():
    """Başarılı olan trade'i tekrar dene"""
    print("🔄 TESTING SUCCESSFUL TRADE PATTERN")
    print("=" * 50)
    
    api_url = "https://api.competitions.recall.network/api/trade/execute"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Başarılı olan trade parametreleri
    trade_data = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH_eth
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",    # USDC_arbitrum
        "amount": "1000000000000000",  # 0.001 WETH in base units
        "reason": "Debug test",
        "fromChain": "evm",
        "toChain": "evm",
        "fromSpecificChain": "eth",
        "toSpecificChain": "arbitrum"
    }
    
    print("📤 Sending trade request...")
    print(f"Trade Data: {json.dumps(trade_data, indent=2)}")
    print()
    
    try:
        response = requests.post(api_url, headers=headers, json=trade_data)
        print(f"📥 Response Status: {response.status_code}")
        print(f"📥 Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ Trade successful!")
            else:
                print(f"❌ Trade failed: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def check_token_addresses():
    """Token adreslerini kontrol et"""
    print("🔍 TOKEN ADDRESS CHECK")
    print("=" * 50)
    
    # Mevcut token adresleri
    token_addresses = {
        "WETH_eth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
        "WETH_polygon": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
        "USDC_arbitrum": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
        "USDC_optimism": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",
        "USDbC_base": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
        "USDC_svm": "So11111111111111111111111111111111111111112"
    }
    
    for token, address in token_addresses.items():
        print(f"🔸 {token}: {address}")

if __name__ == "__main__":
    print("🚀 DEBUG TOKEN CHECK STARTED")
    print("=" * 60)
    
    # 1. Agent bakiyelerini kontrol et
    check_agent_balances()
    
    print("\n" + "=" * 60)
    
    # 2. Token adreslerini kontrol et
    check_token_addresses()
    
    print("\n" + "=" * 60)
    
    # 3. Başarılı trade'i test et
    test_successful_trade()
    
    print("\n" + "=" * 60)
    print("🏁 DEBUG COMPLETE")

















