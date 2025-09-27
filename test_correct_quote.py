#!/usr/bin/env python3
"""
TEST CORRECT QUOTE - Use GET method for /api/trade/quote as per API docs
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_correct_quote():
    """Test /api/trade/quote with GET method as per API docs"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING CORRECT /api/trade/quote WITH GET METHOD")
    print("=" * 60)
    
    # We have USDC on arbitrum (5004.46) and USDC on optimism (5000)
    # Let's trade 1 USDC from arbitrum to optimism using GET method
    
    # Query parameters for GET request
    params = {
        "fromToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",  # USDC on arbitrum
        "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on optimism
        "amount": "1000000",  # 1 USDC in base units
        "fromChain": "evm",
        "fromSpecificChain": "arbitrum",
        "toChain": "evm",
        "toSpecificChain": "optimism"
    }
    
    print("📤 COMPLETE REQUEST:")
    print(f"URL: {api_url}/api/trade/quote")
    print(f"Method: GET")
    print(f"Headers: Authorization: Bearer {api_key[:20]}...")
    print(f"Query Parameters: {json.dumps(params, indent=2)}")
    print()
    
    # Make GET request
    quote_response = requests.get(f"{api_url}/api/trade/quote", 
                                headers={"Authorization": f"Bearer {api_key}"},
                                params=params)
    
    print("📥 COMPLETE RESPONSE:")
    print(f"Status Code: {quote_response.status_code}")
    print(f"Headers: {dict(quote_response.headers)}")
    print(f"Response Body: {quote_response.text}")
    print()
    
    if quote_response.status_code == 200:
        print("✅ SUCCESS! Quote received")
        quote_data = quote_response.json()
        print(f"Quote Data: {json.dumps(quote_data, indent=2)}")
    else:
        print(f"❌ FAILED! Status: {quote_response.status_code}")
        print(f"Error: {quote_response.text}")

if __name__ == "__main__":
    test_correct_quote()

















