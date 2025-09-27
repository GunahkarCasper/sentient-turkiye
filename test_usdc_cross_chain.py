#!/usr/bin/env python3
"""
TEST USDC CROSS CHAIN - Test USDC to USDC cross-chain trade
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_usdc_cross_chain():
    """Test USDC to USDC cross-chain trade"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING USDC CROSS-CHAIN TRADE")
    print("=" * 60)
    
    # Test USDC (SVM) to USDC (EVM - Arbitrum)
    params = {
        "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
        "amount": "1.0",  # 1 USDC
        "fromChain": "svm",
        "fromSpecificChain": "mainnet",
        "toChain": "evm",
        "toSpecificChain": "arbitrum"
    }
    
    print("📤 COMPLETE REQUEST:")
    print(f"URL: {api_url}/api/trade/quote")
    print(f"Method: GET")
    print(f"Headers: Authorization: Bearer {api_key[:20]}...")
    print(f"Query Parameters: {json.dumps(params, indent=2)}")
    print()
    
    # Make GET request for quote
    quote_response = requests.get(f"{api_url}/api/trade/quote", 
                                headers={"Authorization": f"Bearer {api_key}"},
                                params=params)
    
    print("📥 QUOTE RESPONSE:")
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
            
            # Now try to execute the trade
            print("\n🔄 TRYING TO EXECUTE TRADE...")
            
            trade_data = {
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0",
                "reason": "Testing USDC cross-chain trade",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            }
            
            execute_response = requests.post(f"{api_url}/api/trade/execute", 
                                           headers={
                                               "Authorization": f"Bearer {api_key}",
                                               "Content-Type": "application/json"
                                           },
                                           json=trade_data)
            
            print(f"Execute Status: {execute_response.status_code}")
            print(f"Execute Response: {execute_response.text}")
            
        else:
            print("❌ INVALID QUOTE - Negative toAmount")
    else:
        print(f"❌ FAILED! Status: {quote_response.status_code}")
        print(f"Error: {quote_response.text}")

if __name__ == "__main__":
    test_usdc_cross_chain()

















