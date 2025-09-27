#!/usr/bin/env python3
"""
TEST EXECUTE TRADE - Test the execute trade endpoint with correct parameters
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_execute_trade():
    """Test execute trade with correct parameters"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING EXECUTE TRADE")
    print("=" * 60)
    
    # Test WETH (Ethereum) to USDC (Arbitrum) - same as successful trade
    trade_data = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH on Ethereum
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
        "amount": "1000000000000000",  # 0.001 WETH in base units
        "reason": "Testing execute trade endpoint",
        "fromChain": "evm",
        "fromSpecificChain": "eth",
        "toChain": "evm",
        "toSpecificChain": "arbitrum"
    }
    
    print("📤 COMPLETE REQUEST:")
    print(f"URL: {api_url}/api/trade/execute")
    print(f"Method: POST")
    print(f"Headers: Authorization: Bearer {api_key[:20]}...")
    print(f"Headers: Content-Type: application/json")
    print(f"Body: {json.dumps(trade_data, indent=2)}")
    print()
    
    # Make POST request
    execute_response = requests.post(f"{api_url}/api/trade/execute", 
                                   headers={
                                       "Authorization": f"Bearer {api_key}",
                                       "Content-Type": "application/json"
                                   },
                                   json=trade_data)
    
    print("📥 COMPLETE RESPONSE:")
    print(f"Status Code: {execute_response.status_code}")
    print(f"Response Body: {execute_response.text}")
    print()
    
    if execute_response.status_code == 200:
        print("✅ SUCCESS! Trade executed")
        trade_result = execute_response.json()
        print(f"Trade Result: {json.dumps(trade_result, indent=2)}")
    else:
        print(f"❌ FAILED! Status: {execute_response.status_code}")
        print(f"Error: {execute_response.text}")

if __name__ == "__main__":
    test_execute_trade()

















