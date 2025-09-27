#!/usr/bin/env python3
"""
DEBUG REQUEST EXAMPLE - Show exact API request that returns "Insufficient balance"
"""

import requests
import json
from env_config import RECALL_API_KEY

def debug_request_example():
    """Show exact request that returns Insufficient balance error"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    # First, get current balances
    print("🔍 STEP 1: Getting current balances...")
    balance_response = requests.get(f"{api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {api_key}"})
    
    if balance_response.status_code == 200:
        balances = balance_response.json()
        print("✅ Current balances:")
        for balance in balances.get("balances", []):
            print(f"  - {balance.get('token', 'Unknown')}: {balance.get('amount', 0)} on {balance.get('chain', 'Unknown')} = ${balance.get('value', 0):.2f}")
    else:
        print(f"❌ Failed to get balances: {balance_response.status_code}")
        print(balance_response.text)
        return
    
    # Example trade request that fails
    print("\n🔍 STEP 2: Example trade request that returns 'Insufficient balance'...")
    
    # This is the exact request from ultra_aggressive_strategy.py
    trade_data = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH on Ethereum
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",    # USDC on Arbitrum
        "amount": "1000000000000000",  # 0.001 WETH in wei
        "reason": "Ultra aggressive",
        "fromChain": "evm",
        "toChain": "evm",
        "fromSpecificChain": "eth",
        "toSpecificChain": "arbitrum"
    }
    
    print("📤 Sending trade request:")
    print(f"  URL: {api_url}/api/trade/execute")
    print(f"  Headers: Authorization: Bearer {api_key[:10]}...")
    print(f"  Data: {json.dumps(trade_data, indent=2)}")
    
    # Send the request
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{api_url}/api/trade/execute", 
                           headers=headers, 
                           json=trade_data)
    
    print(f"\n📥 Response:")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.text}")
    
    # Try with different amounts
    print("\n🔍 STEP 3: Testing different amounts...")
    
    test_amounts = [
        "100000000000000",   # 0.0001 WETH
        "10000000000000",    # 0.00001 WETH
        "1000000000000",     # 0.000001 WETH (minimum)
        "100000000000",      # 0.0000001 WETH
    ]
    
    for amount in test_amounts:
        trade_data["amount"] = amount
        print(f"\n🧪 Testing amount: {amount} (0.{'0' * (18 - len(amount))}1 WETH)")
        
        response = requests.post(f"{api_url}/api/trade/execute", 
                               headers=headers, 
                               json=trade_data)
        
        print(f"  Status: {response.status_code}")
        print(f"  Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("  ✅ SUCCESS!")
                break
            else:
                print(f"  ❌ Error: {data.get('error', 'Unknown')}")
        else:
            print(f"  ❌ HTTP Error: {response.status_code}")

if __name__ == "__main__":
    debug_request_example()

















