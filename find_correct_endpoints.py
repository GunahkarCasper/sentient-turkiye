#!/usr/bin/env python3
"""
FIND CORRECT ENDPOINTS - Doğru API endpoint'lerini bul
"""

import requests
from env_config import RECALL_API_KEY

def test_endpoints():
    """Farklı endpoint'leri test et"""
    print("🔍 FINDING CORRECT API ENDPOINTS")
    print("=" * 50)
    
    base_url = "https://api.competitions.recall.network"
    headers = {"Authorization": f"Bearer {RECALL_API_KEY}"}
    
    # Olası endpoint'ler
    possible_endpoints = [
        "/api/trade/execute",
        "/api/trade",
        "/trade/execute", 
        "/trade",
        "/api/trade/quote",
        "/trade/quote",
        "/api/agent/trade",
        "/agent/trade",
        "/api/agent/trade/execute",
        "/agent/trade/execute",
        "/api/competition/trade",
        "/competition/trade",
        "/api/competition/trade/execute",
        "/competition/trade/execute"
    ]
    
    working_endpoints = []
    
    for endpoint in possible_endpoints:
        full_url = base_url + endpoint
        
        # GET test
        try:
            response = requests.get(full_url, headers=headers)
            print(f"🔸 GET {endpoint}: {response.status_code}")
            
            if response.status_code == 200:
                print(f"  ✅ GET {endpoint} works!")
                working_endpoints.append(("GET", endpoint))
            elif response.status_code == 405:  # Method not allowed
                print(f"  ⚠️ GET {endpoint} not allowed (try POST)")
            elif response.status_code == 404:
                print(f"  ❌ GET {endpoint} not found")
            else:
                print(f"  ⚠️ GET {endpoint} returned {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ GET {endpoint} error: {e}")
        
        # POST test
        try:
            test_data = {
                "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1000000000000000",
                "reason": "Endpoint test"
            }
            
            response = requests.post(full_url, headers=headers, json=test_data)
            print(f"🔸 POST {endpoint}: {response.status_code}")
            
            if response.status_code == 200:
                print(f"  ✅ POST {endpoint} works!")
                working_endpoints.append(("POST", endpoint))
            elif response.status_code == 400:
                print(f"  ⚠️ POST {endpoint} bad request (might work with correct data)")
                working_endpoints.append(("POST", endpoint))
            elif response.status_code == 404:
                print(f"  ❌ POST {endpoint} not found")
            else:
                print(f"  ⚠️ POST {endpoint} returned {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ POST {endpoint} error: {e}")
        
        print()
    
    return working_endpoints

def test_working_endpoints(working_endpoints):
    """Çalışan endpoint'leri detaylı test et"""
    print("🔄 TESTING WORKING ENDPOINTS")
    print("=" * 50)
    
    base_url = "https://api.competitions.recall.network"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    for method, endpoint in working_endpoints:
        full_url = base_url + endpoint
        
        # Farklı trade data'ları dene
        test_cases = [
            {
                "name": "Basic trade",
                "data": {
                    "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
                    "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                    "amount": "1000000000000000",
                    "reason": "Basic test"
                }
            },
            {
                "name": "Full trade",
                "data": {
                    "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
                    "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                    "amount": "1000000000000000",
                    "reason": "Full test",
                    "fromChain": "evm",
                    "toChain": "evm",
                    "fromSpecificChain": "eth",
                    "toSpecificChain": "arbitrum"
                }
            }
        ]
        
        print(f"🔸 Testing {method} {endpoint}:")
        
        for test_case in test_cases:
            try:
                if method == "GET":
                    response = requests.get(full_url, headers=headers)
                else:
                    response = requests.post(full_url, headers=headers, json=test_case["data"])
                
                print(f"  📤 {test_case['name']}: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        print(f"    ✅ SUCCESS! {test_case['name']} works!")
                        print(f"    📥 Response: {response.text[:200]}...")
                    else:
                        print(f"    ⚠️ Failed: {data.get('error', 'Unknown error')}")
                elif response.status_code == 400:
                    print(f"    ⚠️ Bad request: {response.text[:100]}...")
                else:
                    print(f"    ❌ Error {response.status_code}: {response.text[:100]}...")
                    
            except Exception as e:
                print(f"    ❌ Exception: {e}")
        
        print()

def main():
    print("🚀 FINDING CORRECT API ENDPOINTS")
    print("=" * 60)
    
    # 1. Tüm endpoint'leri test et
    working_endpoints = test_endpoints()
    
    print("=" * 60)
    
    # 2. Çalışan endpoint'leri detaylı test et
    if working_endpoints:
        print(f"✅ Found {len(working_endpoints)} working endpoints:")
        for method, endpoint in working_endpoints:
            print(f"  - {method} {endpoint}")
        print()
        
        test_working_endpoints(working_endpoints)
    else:
        print("❌ No working endpoints found")
    
    print("=" * 60)
    print("🏁 ENDPOINT SEARCH COMPLETE")

if __name__ == "__main__":
    main()

















