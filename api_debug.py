#!/usr/bin/env python3
"""
API Debug - Debug API balance and trading issues
"""

import time
import logging
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIDebugger:
    """Debug API issues"""
    
    def __init__(self):
        self.client = RecallClient()
    
    def debug_portfolio(self):
        """Debug portfolio data"""
        try:
            print("🔍 Debugging Portfolio Data...")
            print("=" * 50)
            
            portfolio = self.client.get_portfolio()
            print(f"Portfolio response: {portfolio}")
            
            if portfolio.get('success'):
                balances = portfolio.get('balances', [])
                print(f"\nFound {len(balances)} balances:")
                
                for i, balance in enumerate(balances):
                    print(f"\nBalance {i+1}:")
                    print(f"  ID: {balance.get('id')}")
                    print(f"  Agent ID: {balance.get('agentId')}")
                    print(f"  Token Address: {balance.get('tokenAddress')}")
                    print(f"  Amount: {balance.get('amount')}")
                    print(f"  Symbol: {balance.get('symbol')}")
                    print(f"  Chain: {balance.get('chain')}")
                    print(f"  Specific Chain: {balance.get('specificChain')}")
                    print(f"  Price: {balance.get('price')}")
                    print(f"  Value: {balance.get('value')}")
                    print(f"  Created: {balance.get('createdAt')}")
                    print(f"  Updated: {balance.get('updatedAt')}")
            else:
                print(f"❌ Portfolio failed: {portfolio.get('error')}")
                
        except Exception as e:
            print(f"❌ Error debugging portfolio: {e}")
    
    def debug_token_price(self):
        """Debug token price fetching"""
        try:
            print("\n💰 Debugging Token Prices...")
            print("=" * 50)
            
            # Test different token addresses
            test_tokens = [
                {"name": "USDC ETH", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "chain": "eth"},
                {"name": "USDC Polygon", "address": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", "chain": "polygon"},
                {"name": "WETH ETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "chain": "eth"},
                {"name": "WETH Polygon", "address": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619", "chain": "polygon"}
            ]
            
            for token in test_tokens:
                print(f"\n🔍 Testing {token['name']}...")
                
                price = self.client.get_token_price(
                    token_address=token['address'],
                    specific_chain=token['chain']
                )
                
                print(f"  Response: {price}")
                
                if price and price.get('success'):
                    print(f"  ✅ Price: ${price.get('price')}")
                else:
                    print(f"  ❌ Failed: {price.get('error', 'Unknown error')}")
                
                time.sleep(1)
                
        except Exception as e:
            print(f"❌ Error debugging token prices: {e}")
    
    def debug_trade_quote(self):
        """Debug trade quote"""
        try:
            print("\n🔄 Debugging Trade Quote...")
            print("=" * 50)
            
            # Test USDC -> WETH on Ethereum
            print("Testing USDC -> WETH on Ethereum...")
            
            quote = self.client.get_trade_quote(
                from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                amount="1000000",  # 1 USDC
                from_specific_chain="eth",
                to_specific_chain="eth"
            )
            
            print(f"Quote response: {quote}")
            
            if quote and not quote.get('error'):
                print("✅ Quote successful!")
                print(f"  From Amount: {quote.get('fromAmount')}")
                print(f"  To Amount: {quote.get('toAmount')}")
                print(f"  Exchange Rate: {quote.get('exchangeRate')}")
                print(f"  Trade Amount USD: {quote.get('tradeAmountUsd')}")
            else:
                print(f"❌ Quote failed: {quote.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Error debugging trade quote: {e}")
    
    def debug_trade_execution(self):
        """Debug trade execution"""
        try:
            print("\n🧪 Debugging Trade Execution...")
            print("=" * 50)
            
            # Test with very small amount
            print("Testing trade with 0.001 USDC...")
            
            result = self.client.execute_trade(
                from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                amount="1000",  # 0.001 USDC (6 decimals)
                reason="API debug test",
                from_specific_chain="eth",
                to_specific_chain="eth"
            )
            
            print(f"Trade response: {result}")
            
            if result.get('success'):
                print("✅ Trade successful!")
            else:
                print(f"❌ Trade failed: {result.get('error')}")
                
        except Exception as e:
            print(f"❌ Error debugging trade execution: {e}")
    
    def test_api_endpoints(self):
        """Test all API endpoints"""
        try:
            print("\n🌐 Testing API Endpoints...")
            print("=" * 50)
            
            # Test profile
            print("\n1. Testing Profile...")
            profile = self.client.get_profile()
            print(f"Profile: {profile}")
            
            # Test competition status
            print("\n2. Testing Competition Status...")
            status = self.client.get_competition_status()
            print(f"Status: {status}")
            
            # Test leaderboard
            print("\n3. Testing Leaderboard...")
            leaderboard = self.client.get_leaderboard()
            print(f"Leaderboard: {leaderboard}")
            
        except Exception as e:
            print(f"❌ Error testing API endpoints: {e}")

def main():
    """Run API debugger"""
    print("🚀 Starting API Debugger...")
    print("🎯 Goal: Debug API issues")
    print("=" * 60)
    
    debugger = APIDebugger()
    
    # Test all endpoints
    debugger.test_api_endpoints()
    
    # Debug portfolio
    debugger.debug_portfolio()
    
    # Debug token prices
    debugger.debug_token_price()
    
    # Debug trade quote
    debugger.debug_trade_quote()
    
    # Debug trade execution
    debugger.debug_trade_execution()
    
    print("\n🏁 API debugging completed!")

if __name__ == "__main__":
    main()






