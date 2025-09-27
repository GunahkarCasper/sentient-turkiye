#!/usr/bin/env python3
"""
Get Real Balances - Updated
Güncellenmiş gerçek bakiye bilgilerini alır
"""

import requests
import json
from env_config import RECALL_API_KEY

def get_real_balances():
    """Get real balance information"""
    url = "https://api.competitions.recall.network/api/agent/balances"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Real balances fetched successfully!")
            print(f"Agent ID: {data['agentId']}")
            print(f"Total balances: {len(data['balances'])}")
            
            total_value = 0
            print("\n📊 Current Balances:")
            print("=" * 60)
            
            for balance in data['balances']:
                if balance['amount'] > 0:
                    value = balance['value']
                    total_value += value
                    print(f"• {balance['symbol']} on {balance['specificChain']}: {balance['amount']:.4f} (${value:.2f})")
            
            print("=" * 60)
            print(f"💰 Total Portfolio Value: ${total_value:.2f}")
            
            return data['balances'], total_value
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            return None, 0
            
    except Exception as e:
        print(f"❌ Error fetching balances: {e}")
        return None, 0

def get_competition_info():
    """Get competition information"""
    # Try different endpoints
    endpoints = [
        "/api/competition/status",
        "/api/competition",
        "/api/status"
    ]
    
    base_url = "https://api.competitions.recall.network"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    for endpoint in endpoints:
        try:
            url = base_url + endpoint
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ Competition info found at: {endpoint}")
                data = response.json()
                print(json.dumps(data, indent=2))
                return data
            else:
                print(f"❌ {endpoint}: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error with {endpoint}: {e}")
    
    print("❌ No working competition endpoint found")
    return None

if __name__ == "__main__":
    print("🔄 Fetching real balance data...")
    balances, total_value = get_real_balances()
    
    if balances:
        print("\n🔄 Fetching competition info...")
        competition_info = get_competition_info()
        
        print("\n✅ All data fetched successfully!")
        print(f"💰 Total Portfolio: ${total_value:.2f}")
        print("🚀 Ready for trading!")
