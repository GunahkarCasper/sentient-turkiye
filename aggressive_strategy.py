#!/usr/bin/env python3
"""
Aggressive Trading Strategy for Recall Competition
Multi-token, multi-chain, dynamic allocation strategy
"""

import time
import logging
import random
from portfolio_manager import PortfolioManager
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AggressiveStrategy:
    """Aggressive multi-token trading strategy"""
    
    def __init__(self):
        self.client = RecallClient()
        self.manager = PortfolioManager()
        
        # Dynamic allocation targets based on market conditions
        self.strategies = {
            "conservative": {
                "USDC": 0.40, "WETH": 0.30, "WBTC": 0.20, "SOL": 0.10
            },
            "balanced": {
                "USDC": 0.25, "WETH": 0.35, "WBTC": 0.25, "SOL": 0.15
            },
            "aggressive": {
                "USDC": 0.15, "WETH": 0.40, "WBTC": 0.30, "SOL": 0.15
            },
            "momentum": {
                "USDC": 0.10, "WETH": 0.45, "WBTC": 0.35, "SOL": 0.10
            }
        }
        
        self.current_strategy = "balanced"
        self.cycle_count = 0
        
    def get_market_sentiment(self):
        """Determine market sentiment and adjust strategy"""
        try:
            # Get current prices
            prices = self.manager.fetch_prices(['USDC', 'WETH', 'WBTC', 'SOL'])
            
            # Simple momentum calculation
            weth_price = prices.get('WETH', 3000)
            btc_price = prices.get('WBTC', 60000)
            sol_price = prices.get('SOL', 100)
            
            # Determine sentiment based on price levels
            if weth_price > 3200 and btc_price > 65000:
                return "momentum"
            elif weth_price > 3100 or btc_price > 62000:
                return "aggressive"
            elif weth_price < 2900 and btc_price < 58000:
                return "conservative"
            else:
                return "balanced"
                
        except Exception as e:
            logger.error(f"Error getting market sentiment: {e}")
            return "balanced"
    
    def execute_aggressive_diversification(self):
        """Execute aggressive diversification strategy"""
        try:
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            # Find Ethereum USDC balance
            eth_usdc = None
            for balance in balances:
                if (balance.get('symbol') == 'USDC' and 
                    balance.get('specificChain') == 'eth'):
                    eth_usdc = balance
                    break
            
            if not eth_usdc:
                logger.warning("No Ethereum USDC found")
                return False
            
            usdc_amount = float(eth_usdc.get('amount', 0))
            if usdc_amount < 100:
                logger.warning("Insufficient Ethereum USDC")
                return False
            
            # Get current strategy
            sentiment = self.get_market_sentiment()
            target_allocations = self.strategies[sentiment]
            
            logger.info(f"Market sentiment: {sentiment}")
            logger.info(f"Target allocations: {target_allocations}")
            
            # Execute trades based on strategy
            total_value = usdc_amount  # Approximate
            successful_trades = 0
            
            for token, target_weight in target_allocations.items():
                if token == 'USDC':
                    continue
                    
                target_value = total_value * target_weight
                if target_value >= 50:  # Minimum trade size
                    try:
                        logger.info(f"Attempting to buy {token} for ${target_value:.2f}")
                        
                        result = self.client.execute_trade(
                            from_token=self.client.TOKEN_MAP['USDC'],
                            to_token=self.client.TOKEN_MAP[token],
                            amount=str(int(target_value * 1e6)),
                            reason=f"Aggressive strategy: {sentiment} allocation for {token}"
                        )
                        
                        if result.get('success'):
                            logger.info(f"✅ Successfully bought {token}")
                            successful_trades += 1
                            time.sleep(2)  # Rate limiting
                        else:
                            logger.warning(f"❌ Failed to buy {token}: {result.get('error')}")
                            
                    except Exception as e:
                        logger.error(f"Error buying {token}: {e}")
            
            return successful_trades > 0
            
        except Exception as e:
            logger.error(f"Error in aggressive diversification: {e}")
            return False
    
    def run_strategy(self):
        """Run the aggressive trading strategy"""
        self.cycle_count += 1
        logger.info(f"🔄 Aggressive Strategy Cycle {self.cycle_count}")
        
        try:
            # Execute aggressive diversification
            success = self.execute_aggressive_diversification()
            
            if success:
                logger.info("✅ Aggressive strategy executed successfully")
            else:
                logger.info("ℹ️ No trades executed in this cycle")
            
            # Run normal rebalancing as backup
            self.manager.rebalance_portfolio()
            
        except Exception as e:
            logger.error(f"Error in strategy cycle: {e}")

def run_aggressive_agent():
    """Run the aggressive trading agent"""
    print("🚀 Starting Aggressive Recall Trading Agent...")
    print("🏆 Competition Mode: Multi-Strategy Trading")
    print("=" * 60)
    
    strategy = AggressiveStrategy()
    
    try:
        while True:
            strategy.run_strategy()
            print("⏳ Waiting 120 seconds before next cycle...")
            time.sleep(120)
            
    except KeyboardInterrupt:
        print("\n🛑 Agent stopped by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    run_aggressive_agent()

