#!/usr/bin/env python3
"""
Working Trading Agent - Focus on getting trades to work
"""

import time
import logging
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WorkingAgent:
    """Working trading agent"""
    
    def __init__(self):
        self.client = RecallClient()
        
    def get_portfolio_details(self):
        """Get detailed portfolio information"""
        try:
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            print("📊 Portfolio Details:")
            for balance in balances:
                symbol = balance.get('symbol', '')
                amount = balance.get('amount', 0)
                chain = balance.get('specificChain', 'unknown')
                token_address = balance.get('tokenAddress', '')
                value = balance.get('value', 0)
                
                print(f"  {symbol} on {chain}: {amount} (${value:.2f}) - {token_address}")
            
            return balances
            
        except Exception as e:
            logger.error(f"Error getting portfolio: {e}")
            return []
    
    def try_cross_chain_trade(self):
        """Try trading between different chains"""
        try:
            print("🔄 Trying cross-chain trade...")
            
            # Try USDC on Ethereum to WETH on Ethereum
            result = self.client.execute_trade(
                from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # Ethereum USDC
                to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # Ethereum WETH
                amount="10000000",  # 10 USDC
                reason="Cross-chain test trade",
                from_specific_chain="eth",
                to_specific_chain="eth"
            )
            
            print(f"Cross-chain trade result: {result}")
            return result.get('success', False)
            
        except Exception as e:
            logger.error(f"Error in cross-chain trade: {e}")
            return False
    
    def try_same_chain_trade(self):
        """Try trading on the same chain"""
        try:
            print("🔄 Trying same-chain trade...")
            
            # Try USDC to WETH on Ethereum
            result = self.client.execute_trade(
                from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                amount="10000000",  # 10 USDC
                reason="Same-chain test trade",
                from_specific_chain="eth",
                to_specific_chain="eth"
            )
            
            print(f"Same-chain trade result: {result}")
            return result.get('success', False)
            
        except Exception as e:
            logger.error(f"Error in same-chain trade: {e}")
            return False
    
    def try_different_amounts(self):
        """Try different trade amounts"""
        amounts = [1000000, 5000000, 10000000, 50000000]  # 1, 5, 10, 50 USDC
        
        for amount in amounts:
            try:
                print(f"🔄 Trying {amount/1000000} USDC trade...")
                
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                    amount=str(amount),
                    reason=f"Testing {amount/1000000} USDC trade",
                    from_specific_chain="eth",
                    to_specific_chain="eth"
                )
                
                if result.get('success'):
                    print(f"✅ {amount/1000000} USDC trade SUCCESSFUL!")
                    return True
                else:
                    print(f"❌ {amount/1000000} USDC failed: {result.get('error')}")
                
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error testing {amount} USDC: {e}")
        
        return False
    
    def run_working_strategy(self):
        """Run the working strategy"""
        print("🚀 Running Working Strategy...")
        print("=" * 50)
        
        # Get portfolio details
        balances = self.get_portfolio_details()
        
        if not balances:
            print("❌ No portfolio data found")
            return False
        
        # Try different approaches
        print("\n🧪 Testing different trade approaches...")
        
        # Test 1: Different amounts
        if self.try_different_amounts():
            return True
        
        # Test 2: Same chain trade
        if self.try_same_chain_trade():
            return True
        
        # Test 3: Cross chain trade
        if self.try_cross_chain_trade():
            return True
        
        print("❌ No successful trades found")
        return False

def run_working_agent():
    """Run the working agent"""
    print("🚀 Starting Working Trading Agent...")
    print("🎯 Goal: Get at least one trade to work")
    print("=" * 60)
    
    agent = WorkingAgent()
    
    try:
        while True:
            success = agent.run_working_strategy()
            
            if success:
                print("🎉 SUCCESS! Trade executed!")
                break
            else:
                print("⏳ No trades successful, waiting 30 seconds...")
                time.sleep(30)
                
    except KeyboardInterrupt:
        print("\n🛑 Agent stopped by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    run_working_agent()

