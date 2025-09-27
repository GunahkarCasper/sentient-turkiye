#!/usr/bin/env python3
"""
Test Trade Agent - Simple trading to verify functionality
"""

import time
import logging
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_simple_trade():
    """Test a simple trade to verify the system works"""
    client = RecallClient()
    
    print("🧪 Testing Simple Trade...")
    
    try:
        # Get portfolio first
        portfolio = client.get_portfolio()
        print(f"Portfolio: {portfolio}")
        
        # Try a very small trade
        print("Attempting test trade: 1 USDC -> WETH on Ethereum")
        
        result = client.execute_trade(
            from_token=client.TOKEN_MAP['USDC'],
            to_token=client.TOKEN_MAP['WETH'],
            amount="1000000",  # 1 USDC (6 decimals)
            reason="Test trade to verify functionality",
            from_specific_chain="eth",
            to_specific_chain="eth"
        )
        
        print(f"Trade result: {result}")
        
        if result.get('success'):
            print("✅ Test trade successful!")
            return True
        else:
            print(f"❌ Test trade failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error in test trade: {e}")
        return False

def test_price_quote():
    """Test getting a price quote"""
    client = RecallClient()
    
    print("💰 Testing Price Quote...")
    
    try:
        quote = client.get_trade_quote(
            from_token=client.TOKEN_MAP['USDC'],
            to_token=client.TOKEN_MAP['WETH'],
            amount="1000000",  # 1 USDC
            from_specific_chain="eth",
            to_specific_chain="eth"
        )
        
        print(f"Price quote: {quote}")
        return True
        
    except Exception as e:
        print(f"❌ Error getting price quote: {e}")
        return False

def test_token_price():
    """Test getting individual token price"""
    client = RecallClient()
    
    print("📊 Testing Token Price...")
    
    try:
        price = client.get_token_price(
            token_address=client.TOKEN_MAP['WETH'],
            specific_chain="eth"
        )
        
        print(f"WETH price: {price}")
        return True
        
    except Exception as e:
        print(f"❌ Error getting token price: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Trade Tests...")
    print("=" * 50)
    
    # Test 1: Token Price
    test_token_price()
    print()
    
    # Test 2: Price Quote
    test_price_quote()
    print()
    
    # Test 3: Simple Trade
    test_simple_trade()
    print()
    
    print("🏁 Tests completed!")

if __name__ == "__main__":
    main()

