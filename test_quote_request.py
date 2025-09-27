#!/usr/bin/env python3
"""
TEST QUOTE REQUEST - Call /api/trade/quote for 1 USDC between chains
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_quote_request():
    """Test /api/trade/quote for 1 USDC between chains"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING /api/trade/quote REQUEST")
    print("=" * 60)
    
    # We have USDC on arbitrum (5004.46) and USDC on optimism (5000)
    # Let's trade 1 USDC from arbitrum to optimism
    
    quote_data = {
        "fromToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",  # USDC on arbitrum
        "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on optimism
        "amount": "1000000",  # 1 USDC in base units (6 decimals)
        "fromChain": "evm",
        "toChain": "evm",
        "fromSpecificChain": "arbitrum",
        "toSpecificChain": "optimism"
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    print("📤 COMPLETE REQUEST:")
    print("=" * 60)
    print(f"URL: {api_url}/api/trade/quote")
    print(f"Method: POST")
    print(f"Headers: {json.dumps(headers, indent=2)}")
    print(f"Body: {json.dumps(quote_data, indent=2)}")
    
    print("\n" + "=" * 60)
    print("📥 MAKING REQUEST...")
    print("=" * 60)
    
    try:
        response = requests.post(f"{api_url}/api/trade/quote", 
                               headers=headers, 
                               json=quote_data)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        print("\n" + "=" * 60)
        print("📋 COMPLETE RESPONSE:")
        print("=" * 60)
        
        if response.status_code == 200:
            try:
                response_json = response.json()
                print(json.dumps(response_json, indent=2, ensure_ascii=False))
            except json.JSONDecodeError as e:
                print(f"JSON decode error: {e}")
                print("Raw text response:")
                print(response.text)
        else:
            print(f"Error status: {response.status_code}")
            print("Raw error response:")
            print(response.text)
            
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_quote_request()

















