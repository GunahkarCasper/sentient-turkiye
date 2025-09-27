#!/usr/bin/env python3
"""
Auto Trading Bot - Gunahkar Casper
Automatically trades with new tokens: MASA, ELX, YBR, SYNT, AIXCB, EMP, BONK, XEN, GMX
"""

import time
import logging
from datetime import datetime
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('auto_trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AutoTradingBot:
    """Automatic trading bot for Gunahkar Casper strategy"""
    
    def __init__(self):
        self.manager = PortfolioManager()
        self.running = False
        self.tick_interval = 60  # 60 seconds between rebalancing attempts
        
        # New tokens to trade
        self.new_tokens = ['MASA', 'ELX', 'YBR', 'SYNT', 'AIXCB', 'EMP', 'BONK', 'XEN', 'GMX']
        
        logger.info("🤖 Auto Trading Bot initialized")
        logger.info(f"🎯 New tokens: {', '.join(self.new_tokens)}")
        logger.info(f"⏰ Tick interval: {self.tick_interval} seconds")
    
    def start(self):
        """Start the auto trading bot"""
        self.running = True
        logger.info("🚀 Starting Auto Trading Bot...")
        logger.info("📊 Bot will automatically trade new tokens based on portfolio rebalancing")
        
        try:
            while self.running:
                try:
                    # Check if we should run rebalancing
                    current_time = datetime.now()
                    logger.info(f"🔄 Auto rebalancing check at {current_time.strftime('%H:%M:%S')}")
                    
                    # Run portfolio rebalancing
                    self.manager.run_rebalancing()
                    
                    # Print portfolio summary
                    self.manager.print_portfolio_summary()
                    
                    # Wait for next tick
                    logger.info(f"⏳ Waiting {self.tick_interval} seconds for next rebalancing...")
                    time.sleep(self.tick_interval)
                    
                except KeyboardInterrupt:
                    logger.info("🛑 Bot stopped by user")
                    self.running = False
                    break
                except Exception as e:
                    logger.error(f"❌ Error in auto trading cycle: {e}")
                    logger.info("⏳ Waiting 30 seconds before retry...")
                    time.sleep(30)
                    
        except Exception as e:
            logger.error(f"❌ Fatal error in auto trading bot: {e}")
        finally:
            logger.info("🏁 Auto Trading Bot stopped")
    
    def stop(self):
        """Stop the auto trading bot"""
        self.running = False
        logger.info("🛑 Stopping Auto Trading Bot...")

def main():
    """Main function"""
    print("🤖 Gunahkar Casper Auto Trading Bot")
    print("=" * 50)
    print("🎯 Trading tokens: MASA, ELX, YBR, SYNT, AIXCB, EMP, BONK, XEN, GMX")
    print("⏰ Rebalancing interval: 60 seconds")
    print("📊 Strategy: Portfolio rebalancing with risk management")
    print("=" * 50)
    
    # Test connection first
    bot = AutoTradingBot()
    
    if bot.manager.client.health_check():
        print("✅ Connected to Recall API")
        print("🚀 Starting auto trading...")
        print("Press Ctrl+C to stop")
        print("-" * 50)
        
        try:
            bot.start()
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
            bot.stop()
    else:
        print("❌ Failed to connect to Recall API")
        print("Please check your API key and network connection")

if __name__ == "__main__":
    main()








