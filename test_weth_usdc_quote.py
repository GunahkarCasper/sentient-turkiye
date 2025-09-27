#!/usr/bin/env python3
"""
TEST WETH TO USDC QUOTE - Test quote between different tokens
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_weth_usdc_quote():
    """Test quote between WETH and USDC using GET method"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING WETH TO USDC QUOTE")
    print("=" * 60)
    
    # Test WETH (Ethereum) to USDC (Arbitrum)
    params = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH on Ethereum
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
        "amount": "1000000000000000",  # 0.001 WETH in base units
        "fromChain": "evm",
        "fromSpecificChain": "eth",
        "toChain": "evm",
        "toSpecificChain": "arbitrum"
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
    print(f"Response Body: {quote_response.text}")
    print()
    
    if quote_response.status_code == 200:
        print("✅ SUCCESS! Quote received")
        quote_data = quote_response.json()
        print(f"Quote Data: {json.dumps(quote_data, indent=2)}")
        
        # Check if quote is valid
        if quote_data.get("toAmount", 0) > 0:
            print("✅ VALID QUOTE - Positive toAmount")
        else:
            print("❌ INVALID QUOTE - Negative toAmount")
    else:
        print(f"❌ FAILED! Status: {quote_response.status_code}")
        print(f"Error: {quote_response.text}")

if __name__ == "__main__":
    test_weth_usdc_quote()

















