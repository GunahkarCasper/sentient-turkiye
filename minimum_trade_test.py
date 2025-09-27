#!/usr/bin/env python3
"""
Test different trade amounts to find minimum
"""

import time
from recall_client import RecallClient

def test_trade_amounts():
    """Test different trade amounts"""
    client = RecallClient()
    
    print("🧪 Testing Different Trade Amounts...")
    print("=" * 50)
    
    # Test amounts (in USDC)
    test_amounts = [0.1, 0.5, 1, 5, 10, 25, 50, 100]
    
    for amount in test_amounts:
        print(f"\nTesting {amount} USDC trade...")
        
        try:
            result = client.execute_trade(
                from_token=client.TOKEN_MAP['USDC'],
                to_token=client.TOKEN_MAP['WETH'],
                amount=str(int(amount * 1e6)),  # Convert to base units
                reason=f"Testing {amount} USDC minimum trade",
                from_specific_chain="eth",
                to_specific_chain="eth"
            )
            
            if result.get('success'):
                print(f"✅ {amount} USDC trade SUCCESSFUL!")
                return amount
            else:
                error = result.get('error', 'Unknown error')
                print(f"❌ {amount} USDC failed: {error}")
                
                # If insufficient balance, stop testing
                if 'Insufficient balance' in str(error):
                    print("🛑 Stopping tests due to insufficient balance")
                    break
                    
        except Exception as e:
            print(f"❌ Error testing {amount} USDC: {e}")
        
        time.sleep(1)  # Rate limiting
    
    return None

def test_different_chains():
    """Test trading on different chains"""
    client = RecallClient()
    
    print("\n🔗 Testing Different Chains...")
    print("=" * 50)
    
    chains = [
        {"chain": "polygon", "symbol": "USDC"},
        {"chain": "base", "symbol": "USDbC"},
        {"chain": "arbitrum", "symbol": "USDC"},
        {"chain": "optimism", "symbol": "USDC"}
    ]
    
    for chain_info in chains:
        chain = chain_info["chain"]
        symbol = chain_info["symbol"]
        
        print(f"\nTesting {symbol} on {chain}...")
        
        try:
            result = client.execute_trade(
                from_token=client.TOKEN_MAP[symbol],
                to_token=client.TOKEN_MAP['WETH'],
                amount="10000000",  # 10 USDC
                reason=f"Testing {symbol} on {chain}",
                from_specific_chain=chain,
                to_specific_chain=chain
            )
            
            if result.get('success'):
                print(f"✅ {symbol} on {chain} SUCCESSFUL!")
                return True
            else:
                error = result.get('error', 'Unknown error')
                print(f"❌ {symbol} on {chain} failed: {error}")
                
        except Exception as e:
            print(f"❌ Error testing {symbol} on {chain}: {e}")
        
        time.sleep(1)
    
    return False

def main():
    """Run all tests"""
    print("🚀 Starting Minimum Trade Tests...")
    
    # Test 1: Different amounts
    min_amount = test_trade_amounts()
    
    if min_amount:
        print(f"\n🎉 Minimum successful trade amount: {min_amount} USDC")
    else:
        print("\n❌ No successful trades found")
    
    # Test 2: Different chains
    chain_success = test_different_chains()
    
    if chain_success:
        print("\n🎉 Found working chain!")
    else:
        print("\n❌ No working chains found")
    
    print("\n🏁 Tests completed!")

if __name__ == "__main__":
    main()

