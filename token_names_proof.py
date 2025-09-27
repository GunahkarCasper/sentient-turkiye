#!/usr/bin/env python3
"""
TOKEN NAMES PROOF - Prove that token names are coming as None
"""

import requests
import json
from env_config import RECALL_API_KEY

def prove_token_names_issue():
    """Prove that token names are None in balances response"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 PROVING TOKEN NAMES ARE NONE ISSUE")
    print("=" * 60)
    
    # Get balances
    print("📊 STEP 1: Getting agent balances...")
    balance_response = requests.get(f"{api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {api_key}"})
    
    if balance_response.status_code == 200:
        balances = balance_response.json()
        print("✅ Balances response received")
        print(f"📋 Total balances: {len(balances.get('balances', []))}")
        
        print("\n🔍 STEP 2: Analyzing token names...")
        print("=" * 60)
        
        for i, balance in enumerate(balances.get("balances", [])):
            print(f"\nBalance #{i+1}:")
            print(f"  Token: '{balance.get('token', 'MISSING')}'")
            print(f"  Token Name: '{balance.get('tokenName', 'MISSING')}'")
            print(f"  Token Symbol: '{balance.get('tokenSymbol', 'MISSING')}'")
            print(f"  Amount: {balance.get('amount', 0)}")
            print(f"  Chain: {balance.get('chain', 'MISSING')}")
            print(f"  Value: ${balance.get('value', 0):.2f}")
            
            # Check if token is None
            if balance.get('token') is None:
                print("  ❌ TOKEN IS NONE!")
            elif balance.get('token') == 'Unknown':
                print("  ❌ TOKEN IS 'Unknown'!")
            else:
                print("  ✅ Token exists")
        
        print("\n" + "=" * 60)
        print("📊 SUMMARY:")
        
        none_count = 0
        unknown_count = 0
        valid_count = 0
        
        for balance in balances.get("balances", []):
            token = balance.get('token')
            if token is None:
                none_count += 1
            elif token == 'Unknown':
                unknown_count += 1
            else:
                valid_count += 1
        
        print(f"  ❌ None tokens: {none_count}")
        print(f"  ❌ 'Unknown' tokens: {unknown_count}")
        print(f"  ✅ Valid tokens: {valid_count}")
        
        if none_count > 0 or unknown_count > 0:
            print(f"\n🚨 PROBLEM CONFIRMED: {none_count + unknown_count} tokens have invalid names!")
            print("This is causing 'Unable to determine price for tokens' errors.")
        
    else:
        print(f"❌ Failed to get balances: {balance_response.status_code}")
        print(balance_response.text)
        return
    
    # Test trade with None token
    print("\n🔍 STEP 3: Testing trade with None token...")
    print("=" * 60)
    
    # Find a balance with None token
    none_token_balance = None
    for balance in balances.get("balances", []):
        if balance.get('token') is None or balance.get('token') == 'Unknown':
            none_token_balance = balance
            break
    
    if none_token_balance:
        print(f"Found balance with None token:")
        print(f"  Amount: {none_token_balance.get('amount')}")
        print(f"  Chain: {none_token_balance.get('chain')}")
        print(f"  Token: '{none_token_balance.get('token')}'")
        
        # Try to use this in a trade
        print("\n🧪 Testing trade with None token...")
        
        trade_data = {
            "fromToken": none_token_balance.get('token'),  # This is None!
            "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
            "amount": str(int(float(none_token_balance.get('amount', 0)) * 1000000)),  # Convert to wei
            "reason": "Testing None token",
            "fromChain": "evm",
            "toChain": "evm",
            "fromSpecificChain": none_token_balance.get('chain', 'eth'),
            "toSpecificChain": "arbitrum"
        }
        
        print(f"Trade data with None token:")
        print(json.dumps(trade_data, indent=2))
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(f"{api_url}/api/trade/execute", 
                               headers=headers, 
                               json=trade_data)
        
        print(f"\nResponse:")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if "Unable to determine price for tokens" in response.text:
            print("\n✅ PROOF CONFIRMED: None token causes 'Unable to determine price for tokens' error!")
        else:
            print("\n❓ Different error received")
    else:
        print("No None token found in balances")

if __name__ == "__main__":
    prove_token_names_issue()

















