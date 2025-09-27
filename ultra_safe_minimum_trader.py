#!/usr/bin/env python3
"""
Ultra Safe Minimum Trader
- Uses only $1-5 per trade
- Maximum 3 trades per day
- Only WETH/USDC pairs
- Conservative risk management
"""

import time
import logging
from datetime import datetime
from recall_client import RecallClient
from portfolio_manager import PortfolioManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class UltraSafeMinimumTrader:
    def __init__(self):
        self.client = RecallClient()
        self.portfolio = PortfolioManager()
        self.daily_trades = 0
        self.max_daily_trades = 3
        self.trade_amount = 1.0  # Only $1 per trade
        self.last_trade_date = None
        
    def reset_daily_counter(self):
        """Reset daily trade counter if it's a new day"""
        today = datetime.now().date()
        if self.last_trade_date != today:
            self.daily_trades = 0
            self.last_trade_date = today
            logger.info(f"🔄 New day started: {today}")
    
    def get_portfolio_status(self):
        """Get current portfolio status"""
        try:
            status = self.portfolio.get_portfolio_status()
            return status
        except Exception as e:
            logger.error(f"❌ Failed to get portfolio status: {e}")
            return None
    
    def execute_safe_trade(self, from_chain, to_chain, token="USDC"):
        """Execute a very safe trade with minimal amount"""
        try:
            # Check if we can trade today
            if self.daily_trades >= self.max_daily_trades:
                logger.info(f"⏸️ Daily trade limit reached ({self.max_daily_trades})")
                return False
            
            # Execute trade with minimal amount
            result = self.client.execute_trade(
                from_chain=from_chain,
                to_chain=to_chain,
                token=token,
                amount=self.trade_amount
            )
            
            if result and result.get('success'):
                self.daily_trades += 1
                logger.info(f"✅ Safe trade successful: {from_chain} -> {to_chain} (${self.trade_amount})")
                return True
            else:
                logger.warning(f"❌ Safe trade failed: {from_chain} -> {to_chain}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Trade error: {e}")
            return False
    
    def run_safe_cycle(self):
        """Run one safe trading cycle"""
        logger.info("🛡️ ULTRA SAFE MINIMUM TRADER")
        logger.info("=" * 50)
        
        # Reset daily counter
        self.reset_daily_counter()
        
        # Get portfolio status
        status = self.get_portfolio_status()
        if not status:
            logger.error("❌ Cannot get portfolio status")
            return
        
        portfolio_value = status.get('total_value', 0)
        logger.info(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
        logger.info(f"📊 Daily Trades: {self.daily_trades}/{self.max_daily_trades}")
        logger.info(f"🎯 Trade Amount: ${self.trade_amount}")
        
        # Only trade if we haven't reached daily limit
        if self.daily_trades < self.max_daily_trades:
            logger.info("🔄 Executing safe trades...")
            
            # Try very safe USDC cross-chain trades
            safe_pairs = [
                ("svm", "optimism", "USDC"),
                ("svm", "arbitrum", "USDC"),
                ("svm", "base", "USDbC")
            ]
            
            trades_executed = 0
            for from_chain, to_chain, token in safe_pairs:
                if self.daily_trades >= self.max_daily_trades:
                    break
                    
                if self.execute_safe_trade(from_chain, to_chain, token):
                    trades_executed += 1
                    time.sleep(5)  # Wait 5 seconds between trades
            
            logger.info(f"✅ Cycle completed: {trades_executed} trades executed")
        else:
            logger.info("⏸️ Daily trade limit reached, waiting...")
        
        logger.info("=" * 50)
    
    def run(self):
        """Main trading loop"""
        logger.info("🚀 Starting Ultra Safe Minimum Trader...")
        logger.info("🛡️ Strategy: Ultra Conservative")
        logger.info(f"💰 Trade Amount: ${self.trade_amount}")
        logger.info(f"📊 Max Daily Trades: {self.max_daily_trades}")
        logger.info("=" * 50)
        
        cycle = 1
        while True:
            try:
                logger.info(f"🔄 Safe Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                self.run_safe_cycle()
                
                # Wait 10 minutes between cycles (very conservative)
                wait_time = 600  # 10 minutes
                logger.info(f"⏳ Waiting {wait_time//60} minutes before next cycle...")
                time.sleep(wait_time)
                cycle += 1
                
            except KeyboardInterrupt:
                logger.info("🛑 Ultra Safe Trader stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Cycle error: {e}")
                time.sleep(60)  # Wait 1 minute on error

if __name__ == "__main__":
    trader = UltraSafeMinimumTrader()
    trader.run()















