#!/usr/bin/env python3
"""
TEST PARAMETER VARIATIONS - Test different parameter combinations
"""

import requests
import json
from env_config import RECALL_API_KEY

def test_parameter_variations():
    """Test different parameter combinations"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 TESTING PARAMETER VARIATIONS")
    print("=" * 60)
    
    # Test cases with different parameter combinations
    test_cases = [
        {
            "name": "MINIMAL - Only required parameters",
            "params": {
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0"
            }
        },
        {
            "name": "WITH CHAINS - Include chain parameters",
            "params": {
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            }
        },
        {
            "name": "WITH SLIPPAGE - Include slippage tolerance",
            "params": {
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0",
                "slippageTolerance": "0.5"
            }
        },
        {
            "name": "FULL - All parameters",
            "params": {
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0",
                "slippageTolerance": "0.5",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 TEST {i}: {test_case['name']}")
        print("-" * 40)
        
        # Test quote first
        print("📤 QUOTE REQUEST:")
        print(f"Parameters: {json.dumps(test_case['params'], indent=2)}")
        
        quote_response = requests.get(f"{api_url}/api/trade/quote", 
                                    headers={"Authorization": f"Bearer {api_key}"},
                                    params=test_case['params'])
        
        print(f"📥 QUOTE RESPONSE:")
        print(f"Status: {quote_response.status_code}")
        print(f"Body: {quote_response.text}")
        
        if quote_response.status_code == 200:
            quote_data = quote_response.json()
            if quote_data.get("toAmount", 0) > 0:
                print("✅ VALID QUOTE - Now testing execute...")
                
                # Test execute with same parameters + reason
                execute_params = test_case['params'].copy()
                execute_params['reason'] = f"Test {i}: {test_case['name']}"
                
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
                    print("✅ SUCCESS! Trade executed")
                else:
                    print("❌ EXECUTE FAILED")
            else:
                print("❌ INVALID QUOTE - Negative toAmount")
        else:
            print("❌ QUOTE FAILED")
        
        print("-" * 40)

if __name__ == "__main__":
    test_parameter_variations()

















