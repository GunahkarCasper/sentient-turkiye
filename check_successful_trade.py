#!/usr/bin/env python3
"""
CHECK SUCCESSFUL TRADE - Başarılı trade'in parametrelerini kontrol et
"""

import requests
import json
from env_config import RECALL_API_KEY

def check_trade_history():
    """Trade geçmişini kontrol et"""
    print("🔍 CHECKING TRADE HISTORY")
    print("=" * 50)
    
    api_url = "https://api.competitions.recall.network/api/trades"
    headers = {"Authorization": f"Bearer {RECALL_API_KEY}"}
    
    try:
        response = requests.get(api_url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            trades = data.get("trades", [])
            
            print(f"✅ Found {len(trades)} trades")
            print()
            
            # Son başarılı trade'i bul
            for trade in trades:
                if trade.get("status") == "Success":
                    print("🎉 SUCCESSFUL TRADE FOUND:")
                    print(f"  - Date: {trade.get('date', 'N/A')}")
                    print(f"  - From: {trade.get('fromToken', 'N/A')}")
                    print(f"  - To: {trade.get('toToken', 'N/A')}")
                    print(f"  - Amount: {trade.get('amount', 'N/A')}")
                    print(f"  - Value: {trade.get('value', 'N/A')}")
                    print(f"  - From Chain: {trade.get('fromChain', 'N/A')}")
                    print(f"  - To Chain: {trade.get('toChain', 'N/A')}")
                    print(f"  - From Specific Chain: {trade.get('fromSpecificChain', 'N/A')}")
                    print(f"  - To Specific Chain: {trade.get('toSpecificChain', 'N/A')}")
                    print(f"  - Reason: {trade.get('reason', 'N/A')}")
                    print()
                    return trade
                    
            print("❌ No successful trades found")
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_exact_successful_trade():
    """Başarılı trade'in tam parametrelerini test et"""
    print("🔄 TESTING EXACT SUCCESSFUL TRADE PARAMETERS")
    print("=" * 50)
    
    # Başarılı trade'in parametreleri (28.08.2025 23:15:33)
    successful_trade = {
        "fromToken": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH_eth
        "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",    # USDC_arbitrum
        "amount": "1000000000000000",  # 0.001 WETH
        "reason": "Exact successful trade test",
        "fromChain": "evm",
        "toChain": "evm", 
        "fromSpecificChain": "eth",
        "toSpecificChain": "arbitrum"
    }
    
    api_url = "https://api.competitions.recall.network/api/trade/execute"
    headers = {
        "Authorization": f"Bearer {RECALL_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print("📤 Sending exact successful trade...")
    print(f"Trade Data: {json.dumps(successful_trade, indent=2)}")
    print()
    
    try:
        response = requests.post(api_url, headers=headers, json=successful_trade)
        print(f"📥 Response Status: {response.status_code}")
        print(f"📥 Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ Exact trade successful!")
                return True
            else:
                print(f"❌ Exact trade failed: {data.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_api_restrictions():
    """API kısıtlamalarını kontrol et"""
    print("🔍 CHECKING API RESTRICTIONS")
    print("=" * 50)
    
    # Farklı endpoint'leri test et
    endpoints = [
        "/api/trade/quote",
        "/api/trade/execute", 
        "/api/trade"
    ]
    
    for endpoint in endpoints:
        api_url = f"https://api.competitions.recall.network{endpoint}"
        headers = {"Authorization": f"Bearer {RECALL_API_KEY}"}
        
        try:
            response = requests.get(api_url, headers=headers)
            print(f"🔸 {endpoint}: {response.status_code}")
            
            if response.status_code == 200:
                print(f"  ✅ {endpoint} is accessible")
            elif response.status_code == 404:
                print(f"  ❌ {endpoint} not found")
            else:
                print(f"  ⚠️ {endpoint} returned {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ {endpoint} error: {e}")

if __name__ == "__main__":
    print("🚀 CHECKING SUCCESSFUL TRADE")
    print("=" * 60)
    
    # 1. Trade geçmişini kontrol et
    successful_trade = check_trade_history()
    
    print("=" * 60)
    
    # 2. API kısıtlamalarını kontrol et
    check_api_restrictions()
    
    print("=" * 60)
    
    # 3. Başarılı trade'i tekrar dene
    if successful_trade:
        test_exact_successful_trade()
    
    print("=" * 60)
    print("🏁 CHECK COMPLETE")

















