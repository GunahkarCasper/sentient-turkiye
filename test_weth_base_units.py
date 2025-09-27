#!/usr/bin/env python3
"""
TEST WETH BASE UNITS - Test WETH trades using base units (wei)
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_weth_base_units():
    """Test WETH trades using base units"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING WETH TRADES WITH BASE UNITS")
    print("=" * 60)
    
    # WETH has 18 decimals, so 0.001 WETH = 1000000000000000 wei
    # Test different amounts in base units
    test_amounts = [
        {
            "name": "0.001 WETH (1e15 wei)",
            "amount": "1000000000000000"  # 0.001 WETH
        },
        {
            "name": "0.01 WETH (1e16 wei)", 
            "amount": "10000000000000000"  # 0.01 WETH
        },
        {
            "name": "0.1 WETH (1e17 wei)",
            "amount": "100000000000000000"  # 0.1 WETH
        },
        {
            "name": "1 WETH (1e18 wei)",
            "amount": "1000000000000000000"  # 1 WETH
        }
    ]
    
    for i, test_amount in enumerate(test_amounts, 1):
        print(f"\n🧪 TEST {i}: {test_amount['name']}")
        print("-" * 40)
        
        # Test WETH (Ethereum) to USDC (Arbitrum)
        params = {
            "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH on Ethereum
            "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
            "amount": test_amount["amount"],
            "fromChain": "evm",
            "fromSpecificChain": "eth",
            "toChain": "evm",
            "toSpecificChain": "arbitrum"
        }
        
        print(f"📤 QUOTE REQUEST:")
        print(f"Amount: {test_amount['name']}")
        print(f"Parameters: {json.dumps(params, indent=2)}")
        
        quote_response = requests.get(f"{api_url}/api/trade/quote", 
                                    headers={"Authorization": f"Bearer {api_key}"},
                                    params=params)
        
        print(f"📥 QUOTE RESPONSE:")
        print(f"Status: {quote_response.status_code}")
        print(f"Body: {quote_response.text}")
        
        if quote_response.status_code == 200:
            quote_data = quote_response.json()
            if quote_data.get("toAmount", 0) > 0:
                print("✅ VALID QUOTE - Now testing execute...")
                
                # Test execute
                execute_params = params.copy()
                execute_params['reason'] = f"Test WETH base units: {test_amount['name']}"
                
                print(f"📤 EXECUTE REQUEST:")
                print(f"Parameters: {json.dumps(execute_params, indent=2)}")
                
                execute_response = requests.post(f"{api_url}/api/trade/execute", 
                                               headers={
                                                   "Authorization": f"Bearer {api_key}",
                                                   "Content-Type": "application/json"
                                               },
                                               json=execute_params)
                
                print(f"📥 EXECUTE RESPONSE:")
                print(f"Status: {execute_response.status_code}")
                print(f"Body: {execute_response.text}")
                
                if execute_response.status_code == 200:
                    print("✅ SUCCESS! WETH trade executed")
                    break  # Stop after first successful trade
                else:
                    print("❌ EXECUTE FAILED")
            else:
                print("❌ INVALID QUOTE - Negative toAmount")
        else:
            print("❌ QUOTE FAILED")
        
        print("-" * 40)

if __name__ == "__main__":
    test_weth_base_units()

















