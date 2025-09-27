#!/usr/bin/env python3
"""
Check Current Balances
Mevcut bakiyeleri kontrol eder
"""

import json
from recall_client import RecallClient

def check_all_balances():
    """Check all balances across chains"""
    
    client = RecallClient()
    
    print("💰 Checking Current Balances...")
    print("=" * 50)
    
    try:
        # Get portfolio
        portfolio = client.get_portfolio()
        
        if portfolio.get('success'):
            balances = portfolio.get('data', {}).get('balances', {})
            
            print("📊 Current Portfolio:")
            print("-" * 30)
            
            total_value = 0
            
            for chain, tokens in balances.items():
                print(f"\n🔗 {chain.upper()} Chain:")
                for token, balance in tokens.items():
                    if float(balance) > 0:
                        print(f"   {token}: {balance}")
                        # Estimate value (rough calculation)
                        if token == "WETH":
                            value = float(balance) * 4500  # ~$4500 per WETH
                        elif token in ["USDC", "USDbC"]:
                            value = float(balance)  # $1 per USDC
                        else:
                            value = float(balance) * 1  # Default $1
                        
                        total_value += value
                        print(f"   💰 Estimated Value: ${value:.2f}")
            
            print(f"\n💵 Total Portfolio Value: ${total_value:.2f}")
            
            return balances, total_value
            
        else:
            print(f"❌ Error getting portfolio: {portfolio.get('error')}")
            return None, 0
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None, 0

def check_competition_status():
    """Check competition status and ranking"""
    
    client = RecallClient()
    
    try:
        status = client.get_competition_status()
        
        if status.get('success'):
            data = status.get('data', {})
            
            print("\n🏆 Competition Status:")
            print("-" * 30)
            print(f"Rank: {data.get('rank', 'N/A')}")
            print(f"Portfolio Value: ${data.get('portfolio_value', 0):.2f}")
            print(f"Total PnL: {data.get('total_pnl', 0):.2f}%")
            print(f"Trades Today: {data.get('trades_today', 0)}")
            
            return data
        else:
            print(f"❌ Error getting competition status: {status.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("🔍 Balance Checker Started")
    print("=" * 50)
    
    # Check balances
    balances, total_value = check_all_balances()
    
    # Check competition status
    competition_data = check_competition_status()
    
    print("\n" + "=" * 50)
    print("✅ Balance check completed!")
    
    if balances:
        print(f"📊 Available for trading: ${total_value:.2f}")
    else:
        print("❌ Could not retrieve balance information")
