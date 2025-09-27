#!/usr/bin/env python3
"""
Chain-Aware Trading System for Recall Competition
Multi-chain, multi-token strategy like Apes Trading Bot
"""

import time
import logging
from portfolio_manager import PortfolioManager
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChainAwareTrader:
    """Chain-aware multi-token trading system"""
    
    def __init__(self):
        self.client = RecallClient()
        self.manager = PortfolioManager()
        
        # Chain-specific strategies
        self.chain_strategies = {
            "eth": {
                "USDC": 0.20, "WETH": 0.45, "WBTC": 0.25, "SOL": 0.10
            },
            "base": {
                "USDbC": 0.15, "WETH": 0.40, "WBTC": 0.30, "SOL": 0.15
            },
            "polygon": {
                "USDC": 0.25, "WETH": 0.35, "WBTC": 0.25, "SOL": 0.15
            }
        }
        
        # Token mapping for different chains
        self.chain_tokens = {
            "eth": {
                "USDC": "0xA0b86a33E6441b8c4C8B8C4C8C4C8C4C8C4C8C4C",
                "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
                "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
                "SOL": "0xD31a59c85aE9D8edEFeC411D448f90841571b89c"
            },
            "base": {
                "USDbC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
                "WETH": "0x4200000000000000000000000000000000000006",
                "WBTC": "0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22",
                "SOL": "0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22"
            }
        }
        
    def get_chain_balances(self):
        """Get balances organized by chain"""
        try:
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            chain_balances = {}
            for balance in balances:
                chain = balance.get('specificChain', 'unknown')
                symbol = balance.get('symbol', '')
                amount = float(balance.get('amount', 0))
                
                if chain not in chain_balances:
                    chain_balances[chain] = {}
                
                if symbol and amount > 0:
                    chain_balances[chain][symbol] = amount
            
            return chain_balances
            
        except Exception as e:
            logger.error(f"Error getting chain balances: {e}")
            return {}
    
    def execute_chain_specific_trades(self):
        """Execute trades based on chain-specific strategies"""
        try:
            chain_balances = self.get_chain_balances()
            logger.info(f"Chain balances: {chain_balances}")
            
            successful_trades = 0
            
            for chain, balances in chain_balances.items():
                if chain not in self.chain_strategies:
                    continue
                
                # Find USDC/USDbC balance for this chain
                stable_coin = None
                stable_amount = 0
                
                if chain == "eth" and "USDC" in balances:
                    stable_coin = "USDC"
                    stable_amount = balances["USDC"]
                elif chain == "base" and "USDbC" in balances:
                    stable_coin = "USDbC"
                    stable_amount = balances["USDbC"]
                
                if not stable_coin or stable_amount < 50:
                    continue
                
                # Get target allocations for this chain
                target_allocations = self.chain_strategies[chain]
                
                logger.info(f"Trading on {chain} with {stable_amount} {stable_coin}")
                
                # Execute trades for this chain
                for token, target_weight in target_allocations.items():
                    if token == stable_coin:
                        continue
                    
                    target_value = stable_amount * target_weight
                    if target_value >= 25:  # Minimum trade size
                        try:
                            logger.info(f"Attempting to buy {token} on {chain} for ${target_value:.2f}")
                            
                            # Use chain-specific token addresses
                            from_token = self.client.TOKEN_MAP[stable_coin]
                            to_token = self.client.TOKEN_MAP[token]
                            
                            result = self.client.execute_trade(
                                from_token=from_token,
                                to_token=to_token,
                                amount=str(int(target_value * 1e6)),
                                reason=f"Chain-specific strategy: {chain} allocation for {token}",
                                from_specific_chain=chain,
                                to_specific_chain=chain
                            )
                            
                            if result.get('success'):
                                logger.info(f"✅ Successfully bought {token} on {chain}")
                                successful_trades += 1
                                time.sleep(3)  # Rate limiting
                            else:
                                logger.warning(f"❌ Failed to buy {token} on {chain}: {result.get('error')}")
                                
                        except Exception as e:
                            logger.error(f"Error buying {token} on {chain}: {e}")
            
            return successful_trades > 0
            
        except Exception as e:
            logger.error(f"Error in chain-specific trading: {e}")
            return False
    
    def execute_small_trades(self):
        """Execute small trades to test different approaches"""
        try:
            chain_balances = self.get_chain_balances()
            
            # Try different trade sizes and chains
            trade_attempts = [
                {"chain": "eth", "amount": 25, "token": "WETH"},
                {"chain": "eth", "amount": 20, "token": "WBTC"},
                {"chain": "base", "amount": 30, "token": "WETH"},
                {"chain": "polygon", "amount": 25, "token": "WETH"}
            ]
            
            for attempt in trade_attempts:
                chain = attempt["chain"]
                amount = attempt["amount"]
                token = attempt["token"]
                
                # Check if we have USDC on this chain
                if chain in chain_balances:
                    stable_coin = "USDC" if chain == "eth" else "USDbC"
                    if stable_coin in chain_balances[chain]:
                        stable_amount = chain_balances[chain][stable_coin]
                        
                        if stable_amount >= amount:
                            try:
                                logger.info(f"Trying small trade: {amount} {stable_coin} -> {token} on {chain}")
                                
                                result = self.client.execute_trade(
                                    from_token=self.client.TOKEN_MAP[stable_coin],
                                    to_token=self.client.TOKEN_MAP[token],
                                    amount=str(int(amount * 1e6)),
                                    reason=f"Small trade test: {token} on {chain}",
                                    from_specific_chain=chain,
                                    to_specific_chain=chain
                                )
                                
                                if result.get('success'):
                                    logger.info(f"✅ Small trade successful: {token} on {chain}")
                                    return True
                                else:
                                    logger.warning(f"❌ Small trade failed: {result.get('error')}")
                                    
                            except Exception as e:
                                logger.error(f"Error in small trade: {e}")
            
            return False
            
        except Exception as e:
            logger.error(f"Error in small trades: {e}")
            return False
    
    def run_chain_aware_strategy(self):
        """Run the chain-aware trading strategy"""
        logger.info("🔄 Running Chain-Aware Trading Strategy")
        
        try:
            # First try chain-specific trades
            success = self.execute_chain_specific_trades()
            
            if not success:
                # If that fails, try small trades
                logger.info("Trying small trades as fallback...")
                success = self.execute_small_trades()
            
            if success:
                logger.info("✅ Chain-aware strategy executed successfully")
            else:
                logger.info("ℹ️ No trades executed in this cycle")
            
            return success
            
        except Exception as e:
            logger.error(f"Error in chain-aware strategy: {e}")
            return False

def run_chain_aware_agent():
    """Run the chain-aware trading agent"""
    print("🚀 Starting Chain-Aware Recall Trading Agent...")
    print("🏆 Competition Mode: Multi-Chain Strategy")
    print("🎯 Target: Beat Apes Trading Bot")
    print("=" * 60)
    
    trader = ChainAwareTrader()
    
    try:
        while True:
            trader.run_chain_aware_strategy()
            print("⏳ Waiting 90 seconds before next cycle...")
            time.sleep(90)
            
    except KeyboardInterrupt:
        print("\n🛑 Agent stopped by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    run_chain_aware_agent()

