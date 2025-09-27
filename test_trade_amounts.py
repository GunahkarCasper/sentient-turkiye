#!/usr/bin/env python3
"""
TEST TRADE AMOUNTS - Farklı trade miktarlarını test et
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_trade_amount(amount_wei, amount_readable):
    """Belirli bir miktarla trade test et"""
    print(f"🔄 Testing amount: {amount_readable} WETH ({amount_wei} wei)")
    
    api_url = "https://api.competitions.recall.network/api/trade/execute"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    trade_data = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH_eth
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",    # USDC_arbitrum
        "amount": str(amount_wei),
        "reason": f"Amount test: {amount_readable} WETH",
        "fromChain": "evm",
        "toChain": "evm",
        "fromSpecificChain": "eth",
        "toSpecificChain": "arbitrum"
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=trade_data)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print(f"✅ SUCCESS! Amount {amount_readable} WETH works!")
                return True
            else:
                error = data.get('error', 'Unknown error')
                print(f"❌ Failed: {error}")
                return False
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    print("🚀 TESTING DIFFERENT TRADE AMOUNTS")
    print("=" * 60)
    
    # Farklı miktarları test et (WETH -> wei)
    test_amounts = [
        (1000000000000000, "0.001"),      # 0.001 WETH
        (10000000000000000, "0.01"),      # 0.01 WETH  
        (100000000000000000, "0.1"),      # 0.1 WETH
        (500000000000000000, "0.5"),      # 0.5 WETH
        (1000000000000000000, "1.0"),     # 1.0 WETH
    ]
    
    successful_amounts = []
    
    for amount_wei, amount_readable in test_amounts:
        print(f"\n{'='*50}")
        if test_trade_amount(amount_wei, amount_readable):
            successful_amounts.append((amount_wei, amount_readable))
            print(f"🎉 Found working amount: {amount_readable} WETH")
            break  # İlk başarılı miktarı bulduk
        print(f"{'='*50}")
    
    print(f"\n{'='*60}")
    print("📊 TEST RESULTS")
    print(f"{'='*60}")
    
    if successful_amounts:
        print("✅ Working amounts found:")
        for amount_wei, amount_readable in successful_amounts:
            print(f"  - {amount_readable} WETH ({amount_wei} wei)")
    else:
        print("❌ No working amounts found")
        print("🔍 All amounts failed - checking balance again...")
        
        # Bakiye kontrolü
        api_url = "https://api.competitions.recall.network/api/agent/balances"
        headers = {"Authorization": f"Bearer {RECALL_API_KEY}"}
        
        try:
            response = requests.get(api_url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                for balance in data.get("balances", []):
                    if balance.get("symbol") == "WETH" and balance.get("specificChain") == "eth":
                        amount = balance.get("amount", 0)
                        print(f"🔸 Current WETH_eth balance: {amount}")
                        break
        except Exception as e:
            print(f"❌ Balance check error: {e}")

if __name__ == "__main__":
    main()

















