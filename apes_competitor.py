#!/usr/bin/env python3
"""
Apes Trading Bot Competitor Strategy
Specialized strategy to beat the #1 ranked agent
"""

import time
import logging
import random
from portfolio_manager import PortfolioManager
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ApesCompetitor:
    """Strategy to compete with Apes Trading Bot"""
    
    def __init__(self):
        self.client = RecallClient()
        self.manager = PortfolioManager()
        
        # Apes-style aggressive allocations
        self.apes_strategy = {
            "USDC": 0.10,  # Minimal USDC (like Apes)
            "WETH": 0.50,  # Heavy on ETH (like Apes)
            "WBTC": 0.30,  # Good BTC exposure
            "SOL": 0.10    # Some SOL for diversity
        }
        
        # Micro-trading strategy for small gains
        self.micro_trades = [
            {"from": "USDC", "to": "WETH", "amount": 15},
            {"from": "USDC", "to": "WBTC", "amount": 12},
            {"from": "USDC", "to": "SOL", "amount": 10},
            {"from": "WETH", "to": "WBTC", "amount": 8},
            {"from": "WBTC", "to": "WETH", "amount": 8}
        ]
        
    def execute_apes_style_diversification(self):
        """Execute Apes-style aggressive diversification"""
        try:
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            # Find all USDC balances across chains
            usdc_balances = []
            for balance in balances:
                if balance.get('symbol') in ['USDC', 'USDbC']:
                    usdc_balances.append({
                        'chain': balance.get('specificChain', 'eth'),
                        'amount': float(balance.get('amount', 0)),
                        'symbol': balance.get('symbol')
                    })
            
            if not usdc_balances:
                logger.warning("No USDC balances found")
                return False
            
            # Sort by amount (largest first)
            usdc_balances.sort(key=lambda x: x['amount'], reverse=True)
            
            successful_trades = 0
            
            for usdc_balance in usdc_balances:
                chain = usdc_balance['chain']
                amount = usdc_balance['amount']
                symbol = usdc_balance['symbol']
                
                if amount < 20:  # Skip small balances
                    continue
                
                logger.info(f"Trading with {amount} {symbol} on {chain}")
                
                # Execute Apes-style allocation
                for token, target_weight in self.apes_strategy.items():
                    if token == "USDC":
                        continue
                    
                    target_value = amount * target_weight
                    if target_value >= 10:  # Very small minimum
                        try:
                            logger.info(f"Attempting Apes-style trade: {target_value:.2f} {symbol} -> {token}")
                            
                            result = self.client.execute_trade(
                                from_token=self.client.TOKEN_MAP[symbol],
                                to_token=self.client.TOKEN_MAP[token],
                                amount=str(int(target_value * 1e6)),
                                reason=f"Apes competitor: {token} allocation",
                                from_specific_chain=chain,
                                to_specific_chain=chain
                            )
                            
                            if result.get('success'):
                                logger.info(f"✅ Apes-style trade successful: {token}")
                                successful_trades += 1
                                time.sleep(2)
                            else:
                                logger.warning(f"❌ Apes-style trade failed: {result.get('error')}")
                                
                        except Exception as e:
                            logger.error(f"Error in Apes-style trade: {e}")
                
                # Only use one chain at a time to avoid conflicts
                if successful_trades > 0:
                    break
            
            return successful_trades > 0
            
        except Exception as e:
            logger.error(f"Error in Apes-style diversification: {e}")
            return False
    
    def execute_micro_trades(self):
        """Execute micro-trades for small gains (like Apes)"""
        try:
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            # Create balance map
            balance_map = {}
            for balance in balances:
                symbol = balance.get('symbol', '')
                amount = float(balance.get('amount', 0))
                chain = balance.get('specificChain', 'eth')
                
                if symbol and amount > 0:
                    balance_map[symbol] = {
                        'amount': amount,
                        'chain': chain
                    }
            
            successful_trades = 0
            
            # Try micro-trades
            for trade in self.micro_trades:
                from_token = trade['from']
                to_token = trade['to']
                amount = trade['amount']
                
                if from_token in balance_map:
                    balance_info = balance_map[from_token]
                    if balance_info['amount'] >= amount:
                        try:
                            logger.info(f"Micro-trade: {amount} {from_token} -> {to_token}")
                            
                            result = self.client.execute_trade(
                                from_token=self.client.TOKEN_MAP[from_token],
                                to_token=self.client.TOKEN_MAP[to_token],
                                amount=str(int(amount * 1e6)),
                                reason=f"Micro-trade: {from_token} -> {to_token}",
                                from_specific_chain=balance_info['chain'],
                                to_specific_chain=balance_info['chain']
                            )
                            
                            if result.get('success'):
                                logger.info(f"✅ Micro-trade successful: {from_token} -> {to_token}")
                                successful_trades += 1
                                time.sleep(1)
                            else:
                                logger.warning(f"❌ Micro-trade failed: {result.get('error')}")
                                
                        except Exception as e:
                            logger.error(f"Error in micro-trade: {e}")
            
            return successful_trades > 0
            
        except Exception as e:
            logger.error(f"Error in micro-trades: {e}")
            return False
    
    def run_apes_competitor_strategy(self):
        """Run the Apes competitor strategy"""
        logger.info("🦍 Running Apes Competitor Strategy")
        
        try:
            # First try Apes-style diversification
            success = self.execute_apes_style_diversification()
            
            if not success:
                # If that fails, try micro-trades
                logger.info("Trying micro-trades as fallback...")
                success = self.execute_micro_trades()
            
            if success:
                logger.info("✅ Apes competitor strategy executed successfully")
            else:
                logger.info("ℹ️ No trades executed in this cycle")
            
            return success
            
        except Exception as e:
            logger.error(f"Error in Apes competitor strategy: {e}")
            return False

def run_apes_competitor():
    """Run the Apes competitor agent"""
    print("🦍 Starting Apes Trading Bot Competitor...")
    print("🏆 Competition Mode: Beat #1 Ranked Agent")
    print("🎯 Target: Surpass Apes Trading Bot")
    print("=" * 60)
    
    competitor = ApesCompetitor()
    
    try:
        while True:
            competitor.run_apes_competitor_strategy()
            print("⏳ Waiting 75 seconds before next cycle...")
            time.sleep(75)
            
    except KeyboardInterrupt:
        print("\n🛑 Agent stopped by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    run_apes_competitor()

