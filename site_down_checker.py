#!/usr/bin/env python3
"""
Site Down Checker
Recall API durumunu kontrol eder
"""

import requests
import time
from datetime import datetime

def check_site_status():
    """Check if Recall site is working"""
    
    urls_to_check = [
        "https://recall.ai",
        "https://api.recall.ai",
        "https://api.competitions.recall.network",
        "https://api.sandbox.competitions.recall.network"
    ]
    
    print("🔍 Checking Recall Site Status...")
    print("=" * 50)
    
    for url in urls_to_check:
        try:
            response = requests.get(url, timeout=10)
            status = "✅ UP" if response.status_code == 200 else f"⚠️ {response.status_code}"
            print(f"{url}: {status}")
            
            if response.status_code == 200:
                print(f"   Content length: {len(response.text)} characters")
            elif response.status_code == 404:
                print("   ❌ Not Found - Site might be down")
            elif response.status_code == 301:
                print("   🔄 Redirect - Check new URL")
                
        except requests.exceptions.RequestException as e:
            print(f"{url}: ❌ DOWN - {e}")
        
        time.sleep(1)
    
    print("=" * 50)
    print(f"⏰ Checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def check_api_endpoints():
    """Check specific API endpoints"""
    
    api_key = "75ed7b5df2c9c706_b81afa8056621cd4"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    endpoints = [
        "/api/competition/status",
        "/api/agent/balances",
        "/api/agent/portfolio"
    ]
    
    base_urls = [
        "https://api.competitions.recall.network",
        "https://api.sandbox.competitions.recall.network"
    ]
    
    print("\n🔍 Checking API Endpoints...")
    print("=" * 50)
    
    for base_url in base_urls:
        print(f"\n📍 Testing: {base_url}")
        
        for endpoint in endpoints:
            url = base_url + endpoint
            try:
                response = requests.get(url, headers=headers, timeout=10)
                status = "✅ 200" if response.status_code == 200 else f"❌ {response.status_code}"
                print(f"   {endpoint}: {status}")
                
                if response.status_code == 200:
                    print(f"      Response: {response.text[:100]}...")
                elif response.status_code == 404:
                    print("      ❌ Endpoint not found")
                elif response.status_code == 401:
                    print("      🔐 Unauthorized - Check API key")
                    
            except requests.exceptions.RequestException as e:
                print(f"   {endpoint}: ❌ ERROR - {e}")
            
            time.sleep(1)

if __name__ == "__main__":
    check_site_status()
    check_api_endpoints()
    
    print("\n💡 Recommendations:")
    print("1. Check https://recall.ai for site status")
    print("2. Check Discord/Telegram for announcements")
    print("3. Try sandbox API if production is down")
    print("4. Wait and retry later")
















