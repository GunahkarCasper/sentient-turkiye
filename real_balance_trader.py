#!/usr/bin/env python3
"""
Real Balance Trader - Correct Balance Parsing
Gerçek bakiyeleri doğru parse eden trading agent
"""

import random
import time
import logging
import math
from datetime import datetime, timedelta
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# GERÇEK BAKİYELER (API'den alınan)
REAL_BALANCES = [
    {
        "chain": "eth",
        "symbol": "WETH",
        "amount": 1.678712648173881,
        "value": 7543.60,
        "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
    },
    {
        "chain": "polygon", 
        "symbol": "WETH",
        "amount": 1.3590444145220781,
        "value": 6105.17,
        "address": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619"
    },
    {
        "chain": "base",
        "symbol": "USDbC", 
        "amount": 4776.557264387872,
        "value": 4777.13,
        "address": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA"
    },
    {
        "chain": "arbitrum",
        "symbol": "USDC",
        "amount": 6260.740232162653,
        "value": 6257.61,
        "address": "0xaf88d065e77c8cc2239327c5edb3a432268e5831"
    },
    {
        "chain": "optimism",
        "symbol": "USDC", 
        "amount": 1950.493919230375,
        "value": 1949.91,
        "address": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"
    },
    {
        "chain": "svm",
        "symbol": "USDC",
        "amount": 2027.066840952678,
        "value": 2026.66,
        "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
    }
]

TOTAL_PORTFOLIO_VALUE = 28660.08

# Trading Settings
MAX_DAILY_TRADES = 25
MAX_CONCURRENT_POSITIONS = 2
DAILY_LOSS_LIMIT_PCT = 0.02
STOP_LOSS_PCT = 0.04
TAKE_PROFIT_PCT = 0.06

STATE = {
    "open_positions": [],
    "daily_pnl": 0.0,
    "trades_today": 0,
    "today_date": datetime.utcnow().date(),
    "last_trade_time": 0,
    "total_pnl": 0.0,
    "winning_trades": 0,
    "losing_trades": 0
}

class RealBalanceTrader:
    """Real balance based trader"""
    
    def __init__(self):
        self.client = RecallClient()
        self.successful_trades = 0
        self.failed_trades = 0
        
    def get_trading_pairs(self):
        """Get available trading pairs from real balances"""
        trading_pairs = []
        
        for balance in REAL_BALANCES:
            if balance['amount'] > 0:
                # Create trading pairs
                if balance['symbol'] == 'WETH':
                    # WETH -> USDC trades
                    usdc_address = self.get_usdc_address(balance['chain'])
                    if usdc_address:
                        trading_pairs.append({
                            "from_token": balance['address'],
                            "to_token": usdc_address,
                            "from_symbol": "WETH",
                            "to_symbol": "USDC",
                            "chain": balance['chain'],
                            "available_amount": balance['amount'],
                            "available_value": balance['value'],
                            "direction": "SELL_WETH"
                        })
                
                elif balance['symbol'] in ['USDC', 'USDbC']:
                    # USDC -> WETH trades
                    weth_address = self.get_weth_address(balance['chain'])
                    if weth_address:
                        trading_pairs.append({
                            "from_token": balance['address'],
                            "to_token": weth_address,
                            "from_symbol": balance['symbol'],
                            "to_symbol": "WETH", 
                            "chain": balance['chain'],
                            "available_amount": balance['amount'],
                            "available_value": balance['value'],
                            "direction": "BUY_WETH"
                        })
        
        return trading_pairs
    
    def get_usdc_address(self, chain):
        """Get USDC address for chain"""
        usdc_map = {
            "eth": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            "polygon": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
            "base": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # USDbC on Base
            "arbitrum": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
            "optimism": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"
        }
        return usdc_map.get(chain)
    
    def get_weth_address(self, chain):
        """Get WETH address for chain"""
        weth_map = {
            "eth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
            "polygon": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
            "base": "0x4200000000000000000000000000000000000006",
            "arbitrum": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",
            "optimism": "0x4200000000000000000000000000000000000006"
        }
        return weth_map.get(chain)
    
    def calculate_trade_amount(self, available_value, direction):
        """Calculate safe trade amount"""
        # Base trade size: 3-8% of portfolio
        base_pct = random.uniform(0.03, 0.08)
        
        # Calculate USD value to trade
        trade_value = TOTAL_PORTFOLIO_VALUE * base_pct
        
        # Don't exceed 50% of available balance
        max_trade_value = available_value * 0.5
        trade_value = min(trade_value, max_trade_value)
        
        # Minimum $100 trade
        if trade_value < 100:
            trade_value = min(100, available_value * 0.3)
        
        return trade_value
    
    def should_trade(self, pair):
        """Simple trading decision"""
        # Random trading decision for now
        # In real implementation, use technical analysis
        
        # 30% chance to trade
        if random.random() < 0.3:
            return True
        return False
    
    def execute_trade(self, pair, trade_value):
        """Execute a trade"""
        global STATE
        
        try:
            # Check limits
            if STATE['trades_today'] >= MAX_DAILY_TRADES:
                logger.info("🚫 Daily trade limit reached")
                return False
            
            if len(STATE['open_positions']) >= MAX_CONCURRENT_POSITIONS:
                logger.info("🚫 Max concurrent positions reached")
                return False
            
            # Calculate token amount
            if pair['from_symbol'] == 'WETH':
                # Selling WETH
                weth_price = 4493.0  # Current WETH price
                token_amount = trade_value / weth_price
                amount_str = str(int(token_amount * 1e18))  # WETH has 18 decimals
            else:
                # Buying with USDC
                token_amount = trade_value
                amount_str = str(int(token_amount * 1e6))  # USDC has 6 decimals
            
            # Check if we have enough balance
            if pair['from_symbol'] == 'WETH':
                if token_amount > pair['available_amount']:
                    token_amount = pair['available_amount'] * 0.8
                    amount_str = str(int(token_amount * 1e18))
            else:
                if token_amount > pair['available_amount']:
                    token_amount = pair['available_amount'] * 0.8
                    amount_str = str(int(token_amount * 1e6))
            
            # Execute trade via API
            result = self.client.execute_trade(
                from_token=pair['from_token'],
                to_token=pair['to_token'],
                amount=amount_str,
                reason=f"Real Balance: {pair['direction']} on {pair['chain']}",
                from_specific_chain=pair['chain'],
                to_specific_chain=pair['chain']
            )
            
            if result.get('success'):
                STATE['trades_today'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                logger.info(f"✅ Trade executed: {pair['direction']} ${trade_value:.2f} on {pair['chain']}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing trade: {e}")
            self.failed_trades += 1
            return False
    
    def run_trading_cycle(self):
        """Run one trading cycle"""
        try:
            logger.info("🔄 Running Real Balance Trading Cycle...")
            
            # Get available trading pairs
            trading_pairs = self.get_trading_pairs()
            
            logger.info(f"💰 Found {len(trading_pairs)} trading pairs")
            
            # Show available pairs
            for pair in trading_pairs:
                logger.info(f"   {pair['direction']}: ${pair['available_value']:.2f} on {pair['chain']}")
            
            # Try to make trades
            trades_made = 0
            for pair in trading_pairs:
                if trades_made >= 3:  # Max 3 trades per cycle
                    break
                
                if self.should_trade(pair):
                    trade_value = self.calculate_trade_amount(pair['available_value'], pair['direction'])
                    
                    if self.execute_trade(pair, trade_value):
                        trades_made += 1
                        time.sleep(10)  # Wait between trades
            
            logger.info(f"✅ Trading cycle completed. Made {trades_made} trades.")
            
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}")

def main():
    """Main function"""
    trader = RealBalanceTrader()
    
    print("💰 Real Balance Trader Started")
    print(f"📊 Total Portfolio Value: ${TOTAL_PORTFOLIO_VALUE:,.2f}")
    print("🔄 Available Trading Pairs:")
    
    # Show available balances
    for balance in REAL_BALANCES:
        print(f"   • {balance['symbol']} on {balance['chain']}: {balance['amount']:.4f} (${balance['value']:.2f})")
    
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🔄 Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run trading cycle
            trader.run_trading_cycle()
            
            print(f"✅ Cycle {cycle} completed")
            print(f"📊 Daily Trades: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            print(f"✅ Successful: {trader.successful_trades}")
            print(f"❌ Failed: {trader.failed_trades}")
            
            print("⏳ Waiting 90 seconds before next cycle...")
            time.sleep(90)
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Real Balance Trader stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 90 seconds...")
            time.sleep(90)

if __name__ == "__main__":
    main()
















