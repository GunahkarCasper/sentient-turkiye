#!/usr/bin/env python3
"""
TEAM REQUEST EXAMPLE - Exact request that returns "Insufficient balance"
"""

import requests
import json
from env_config import RECALL_API_KEY

def show_request_example():
    """Show exact request that returns Insufficient balance error"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    # Current balances
    print("=== CURRENT BALANCES ===")
    balance_response = requests.get(f"{api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {api_key}"})
    
    if balance_response.status_code == 200:
        balances = balance_response.json()
        for balance in balances.get("balances", []):
            print(f"Token: {balance.get('token', 'Unknown')}")
            print(f"Amount: {balance.get('amount', 0)}")
            print(f"Chain: {balance.get('chain', 'Unknown')}")
            print(f"Value: ${balance.get('value', 0):.2f}")
            print("---")
    
    # Example trade request that fails
    print("\n=== EXAMPLE TRADE REQUEST ===")
    print("This request returns 'Insufficient balance' error:")
    
    trade_data = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
        "amount": "1000000000000000",
        "reason": "Ultra aggressive",
        "fromChain": "evm",
        "toChain": "evm",
        "fromSpecificChain": "eth",
        "toSpecificChain": "arbitrum"
    }
    
    print(f"URL: {api_url}/api/trade/execute")
    print(f"Method: POST")
    print(f"Headers: Authorization: Bearer {api_key[:10]}...")
    print(f"Data: {json.dumps(trade_data, indent=2)}")
    
    # Send request
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{api_url}/api/trade/execute", 
                           headers=headers, 
                           json=trade_data)
    
    print(f"\n=== RESPONSE ===")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

if __name__ == "__main__":
    show_request_example()

















