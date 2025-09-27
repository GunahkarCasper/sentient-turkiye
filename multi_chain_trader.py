#!/usr/bin/env python3
"""
Multi-Chain Trader - Trade from different chains
"""

import time
import logging
from recall_client import RecallClient
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultiChainTrader:
    """Trade from different chains"""
    
    def __init__(self):
        self.client = RecallClient()
        self.portfolio_manager = PortfolioManager()
        
        # Chain-specific token addresses
        self.chain_tokens = {
            "polygon": {
                "USDC": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
                "WETH": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619"
            },
            "base": {
                "USDbC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
                "WETH": "0x4200000000000000000000000000000000000006"
            },
            "arbitrum": {
                "USDC": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
                "WETH": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"
            },
            "optimism": {
                "USDC": "0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85",
                "WETH": "0x4200000000000000000000000000000000000006"
            }
        }
        
        # Working amounts
        self.working_amounts = [0.001, 0.005, 0.01, 0.05, 0.1]
    
    def test_chain_trade(self, chain, from_token, to_token, amount):
        """Test trade on specific chain"""
        try:
            print(f"🔄 Testing {amount} {from_token} -> {to_token} on {chain}...")
            
            from_address = self.chain_tokens[chain][from_token]
            to_address = self.chain_tokens[chain][to_token]
            
            result = self.client.execute_trade(
                from_token=from_address,
                to_token=to_address,
                amount=str(int(amount * 1e6)),  # Convert to base units
                reason=f"Chain test: {amount} {from_token} -> {to_token} on {chain}",
                from_specific_chain=chain,
                to_specific_chain=chain
            )
            
            if result.get('success'):
                print(f"  ✅ SUCCESS! {amount} {from_token} -> {to_token} on {chain}")
                return True
            else:
                error = result.get('error', 'Unknown error')
                print(f"  ❌ FAILED: {error}")
                return False
                
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            return False
    
    def find_working_chain(self):
        """Find a working chain for trading"""
        print("🔍 Finding working chain...")
        
        for chain in ["polygon", "base", "arbitrum", "optimism"]:
            print(f"\n📡 Testing {chain.upper()} chain...")
            
            # Test USDC/USDbC -> WETH
            if chain == "base":
                from_token = "USDbC"
            else:
                from_token = "USDC"
            
            for amount in self.working_amounts:
                if self.test_chain_trade(chain, from_token, "WETH", amount):
                    return chain, from_token, amount
                time.sleep(1)  # Rate limiting
        
        return None, None, None
    
    def execute_chain_trades(self, chain, from_token, amount):
        """Execute multiple trades on working chain"""
        print(f"\n🚀 Executing trades on {chain.upper()} with {amount} {from_token}...")
        
        successful_trades = 0
        max_trades = 5  # Limit trades to avoid over-trading
        
        for i in range(max_trades):
            try:
                print(f"Trade {i+1}/{max_trades}...")
                
                from_address = self.chain_tokens[chain][from_token]
                to_address = self.chain_tokens[chain]["WETH"]
                
                result = self.client.execute_trade(
                    from_token=from_address,
                    to_token=to_address,
                    amount=str(int(amount * 1e6)),
                    reason=f"Multi-chain trade {i+1}: {amount} {from_token} -> WETH on {chain}",
                    from_specific_chain=chain,
                    to_specific_chain=chain
                )
                
                if result.get('success'):
                    print(f"  ✅ Trade {i+1} successful!")
                    successful_trades += 1
                else:
                    print(f"  ❌ Trade {i+1} failed: {result.get('error')}")
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                print(f"  ❌ Trade {i+1} error: {e}")
            
            # Check if we have enough trades
            if successful_trades >= 3:
                print(f"✅ Achieved {successful_trades} successful trades, stopping...")
                break
        
        return successful_trades
    
    def print_portfolio_status(self):
        """Print current portfolio status"""
        print("\n📊 Current Portfolio Status:")
        print("=" * 50)
        
        try:
            self.portfolio_manager.print_portfolio_summary()
        except Exception as e:
            print(f"❌ Error printing portfolio: {e}")
    
    def run_agent(self):
        """Main agent loop"""
        print("🚀 Starting Multi-Chain Trading Agent...")
        print("🎯 Goal: Trade from different chains")
        print("=" * 60)
        
        cycle = 0
        
        try:
            while True:
                cycle += 1
                print(f"\n🔄 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print("=" * 50)
                
                # Step 1: Print current portfolio
                self.print_portfolio_status()
                
                # Step 2: Find working chain (if not already found)
                if cycle == 1:
                    working_chain, from_token, amount = self.find_working_chain()
                    if working_chain:
                        print(f"\n🎉 Found working chain: {working_chain.upper()}")
                        print(f"   Working combination: {from_token} -> WETH")
                        print(f"   Working amount: {amount}")
                    else:
                        print("\n❌ No working chain found")
                        time.sleep(60)
                        continue
                else:
                    # Use previously found working chain
                    working_chain = "polygon"  # Default to polygon
                    from_token = "USDC"
                    amount = 0.001
                
                # Step 3: Execute trades on working chain
                if cycle <= 3:  # Only trade in first few cycles
                    successful_trades = self.execute_chain_trades(working_chain, from_token, amount)
                    print(f"✅ Completed {successful_trades} trades on {working_chain.upper()}")
                
                # Step 4: Wait before next cycle
                print(f"\n⏳ Waiting 180 seconds before next cycle...")
                time.sleep(180)
                
        except KeyboardInterrupt:
            print("\n🛑 Agent stopped by user")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")

def main():
    """Run the multi-chain trading agent"""
    agent = MultiChainTrader()
    agent.run_agent()

if __name__ == "__main__":
    main()






