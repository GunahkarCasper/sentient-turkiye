#!/usr/bin/env python3
"""
Working Trading Agent - Uses small amounts that work with the API
"""

import time
import logging
from recall_client import RecallClient
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WorkingTradingAgent:
    """Working trading agent with small amounts"""
    
    def __init__(self):
        self.client = RecallClient()
        self.portfolio_manager = PortfolioManager()
        
        # Working trade amounts (API debug'da çalışan)
        self.working_amounts = [0.001, 0.005, 0.01, 0.05, 0.1]
        
        # Working token combinations
        self.working_combinations = [
            {
                "from_token": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                "to_token": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                "from_chain": "eth",
                "to_chain": "eth",
                "symbol": "WETH"
            },
            {
                "from_token": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                "to_token": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",   # WBTC
                "from_chain": "eth",
                "to_chain": "eth",
                "symbol": "WBTC"
            },
            {
                "from_token": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                "to_token": "So11111111111111111111111111111111111111112",  # SOL
                "from_chain": "eth",
                "to_chain": "eth",
                "symbol": "SOL"
            }
        ]
    
    def test_small_trade(self, combination, amount_usdc):
        """Test a small trade with specific amount"""
        try:
            print(f"🔄 Testing {amount_usdc} USDC -> {combination['symbol']}...")
            
            result = self.client.execute_trade(
                from_token=combination['from_token'],
                to_token=combination['to_token'],
                amount=str(int(amount_usdc * 1e6)),  # Convert to base units
                reason=f"Small trade test: {amount_usdc} USDC -> {combination['symbol']}",
                from_specific_chain=combination['from_chain'],
                to_specific_chain=combination['to_chain']
            )
            
            if result.get('success'):
                print(f"  ✅ SUCCESS! {amount_usdc} USDC -> {combination['symbol']}")
                return True
            else:
                error = result.get('error', 'Unknown error')
                print(f"  ❌ FAILED: {error}")
                return False
                
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            return False
    
    def find_working_amount(self):
        """Find the smallest working amount"""
        print("🔍 Finding working trade amount...")
        
        for amount in self.working_amounts:
            for combination in self.working_combinations:
                if self.test_small_trade(combination, amount):
                    return amount, combination
                time.sleep(1)  # Rate limiting
        
        return None, None
    
    def execute_diversification_trades(self, working_amount, working_combination):
        """Execute multiple small trades to diversify portfolio"""
        print(f"\n🚀 Executing diversification trades with {working_amount} USDC...")
        
        successful_trades = 0
        max_trades = 10  # Maximum number of trades to avoid over-trading
        
        for i in range(max_trades):
            try:
                print(f"Trade {i+1}/{max_trades}...")
                
                result = self.client.execute_trade(
                    from_token=working_combination['from_token'],
                    to_token=working_combination['to_token'],
                    amount=str(int(working_amount * 1e6)),
                    reason=f"Diversification trade {i+1}: {working_amount} USDC -> {working_combination['symbol']}",
                    from_specific_chain=working_combination['from_chain'],
                    to_specific_chain=working_combination['to_chain']
                )
                
                if result.get('success'):
                    print(f"  ✅ Trade {i+1} successful!")
                    successful_trades += 1
                else:
                    print(f"  ❌ Trade {i+1} failed: {result.get('error')}")
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                print(f"  ❌ Trade {i+1} error: {e}")
            
            # Check if we have enough diversification
            if successful_trades >= 3:
                print(f"✅ Achieved {successful_trades} successful trades, stopping...")
                break
        
        return successful_trades
    
    def run_portfolio_rebalancing(self):
        """Run portfolio rebalancing with working amounts"""
        print("\n⚖️ Running portfolio rebalancing...")
        
        try:
            self.portfolio_manager.run_rebalancing()
        except Exception as e:
            print(f"❌ Rebalancing error: {e}")
    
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
        print("🚀 Starting Working Trading Agent...")
        print("🎯 Goal: Execute successful trades with small amounts")
        print("=" * 60)
        
        cycle = 0
        
        try:
            while True:
                cycle += 1
                print(f"\n🔄 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print("=" * 50)
                
                # Step 1: Print current portfolio
                self.print_portfolio_status()
                
                # Step 2: Find working amount (if not already found)
                if cycle == 1:
                    working_amount, working_combination = self.find_working_amount()
                    if working_amount:
                        print(f"\n🎉 Found working amount: {working_amount} USDC")
                        print(f"   Working combination: USDC -> {working_combination['symbol']}")
                    else:
                        print("\n❌ No working amount found, trying rebalancing...")
                        self.run_portfolio_rebalancing()
                        time.sleep(60)
                        continue
                else:
                    # Use previously found working amount
                    working_amount = 0.001  # Default working amount
                    working_combination = self.working_combinations[0]  # Default combination
                
                # Step 3: Execute diversification trades
                if cycle <= 3:  # Only diversify in first few cycles
                    successful_trades = self.execute_diversification_trades(working_amount, working_combination)
                    print(f"✅ Completed {successful_trades} diversification trades")
                
                # Step 4: Run portfolio rebalancing
                self.run_portfolio_rebalancing()
                
                # Step 5: Wait before next cycle
                print(f"\n⏳ Waiting 120 seconds before next cycle...")
                time.sleep(120)
                
        except KeyboardInterrupt:
            print("\n🛑 Agent stopped by user")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")

def main():
    """Run the working trading agent"""
    agent = WorkingTradingAgent()
    agent.run_agent()

if __name__ == "__main__":
    main()






