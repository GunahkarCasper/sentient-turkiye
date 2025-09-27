#!/usr/bin/env python3
"""
GET FULL BALANCES - Get complete raw response from /api/agent/balances
"""

import requests
import json
from env_config import RECALL_API_KEY

def get_full_balances():
    """Get complete raw response from /api/agent/balances"""
    
    api_key = RECALL_API_KEY
    api_url = "https://api.competitions.recall.network"
    
    print("🔍 GETTING FULL /api/agent/balances RESPONSE")
    print("=" * 60)
    
    # Get balances
    print("📊 Making request to /api/agent/balances...")
    balance_response = requests.get(f"{api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {api_key}"})
    
    print(f"Status Code: {balance_response.status_code}")
    print(f"Headers: {dict(balance_response.headers)}")
    print("\n" + "=" * 60)
    print("📋 COMPLETE RAW RESPONSE:")
    print("=" * 60)
    
    if balance_response.status_code == 200:
        try:
            # Get raw JSON response
            raw_json = balance_response.json()
            print(json.dumps(raw_json, indent=2, ensure_ascii=False))
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print("Raw text response:")
            print(balance_response.text)
    else:
        print(f"Error status: {balance_response.status_code}")
        print("Raw error response:")
        print(balance_response.text)

if __name__ == "__main__":
    get_full_balances()

















