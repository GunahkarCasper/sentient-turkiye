#!/usr/bin/env python3
"""
Minimum Trade Ensurer - Yarışma Kurallarına Uygun
Günlük minimum trade yaparak diskalifiye olmayı önler
"""

import random
import time
import logging
from datetime import datetime, timedelta
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# YARIŞMA KURALLARI AYARLARI
MIN_DAILY_TRADES = 5  # Minimum günlük trade
MAX_DAILY_TRADES = 30  # Maksimum günlük trade
SAFE_TRADE_SIZE = 0.02  # %2 güvenli trade boyutu

# Güncel bakiye verileri
REAL_BALANCES = [
    {
        "chain": "eth",
        "symbol": "WETH",
        "amount": 1.678712648173881,
        "value": 7523.82,
        "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
    },
    {
        "chain": "polygon", 
        "symbol": "WETH",
        "amount": 1.3590444145220781,
        "value": 6090.71,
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
        "value": 6256.98,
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

TOTAL_PORTFOLIO_VALUE = 28625.21

STATE = {
    "trades_today": 0,
    "today_date": datetime.utcnow().date(),
    "last_trade_time": 0,
    "successful_trades": 0,
    "failed_trades": 0
}

class MinimumTradeEnsurer:
    """Minimum trade gerekliliğini sağlayan agent"""
    
    def __init__(self):
        self.client = RecallClient()
        
    def get_safe_trading_pairs(self):
        """Güvenli trading çiftleri"""
        pairs = []
        
        # WETH <-> USDC çiftleri (en güvenli)
        for balance in REAL_BALANCES:
            if balance['symbol'] == 'WETH':
                # WETH -> USDC
                usdc_address = self.get_usdc_address(balance['chain'])
                if usdc_address:
                    pairs.append({
                        "from_token": balance['address'],
                        "to_token": usdc_address,
                        "from_symbol": "WETH",
                        "to_symbol": "USDC",
                        "chain": balance['chain'],
                        "direction": "SELL_WETH",
                        "safe": True
                    })
            
            elif balance['symbol'] in ['USDC', 'USDbC']:
                # USDC -> WETH
                weth_address = self.get_weth_address(balance['chain'])
                if weth_address:
                    pairs.append({
                        "from_token": balance['address'],
                        "to_token": weth_address,
                        "from_symbol": balance['symbol'],
                        "to_symbol": "WETH",
                        "chain": balance['chain'],
                        "direction": "BUY_WETH",
                        "safe": True
                    })
        
        return pairs
    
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
    
    def calculate_safe_trade_amount(self, available_value):
        """Calculate safe trade amount"""
        # Güvenli trade size: %2 of portfolio
        trade_value = TOTAL_PORTFOLIO_VALUE * SAFE_TRADE_SIZE
        
        # Don't exceed 30% of available balance
        max_trade_value = available_value * 0.3
        trade_value = min(trade_value, max_trade_value)
        
        # Minimum $50 trade
        if trade_value < 50:
            trade_value = min(50, available_value * 0.2)
        
        return trade_value
    
    def execute_safe_trade(self, pair):
        """Execute safe trade"""
        global STATE
        
        try:
            # Check if we need more trades today
            if STATE['trades_today'] >= MAX_DAILY_TRADES:
                logger.info("🚫 Daily trade limit reached")
                return False
            
            # Calculate trade amount
            trade_value = self.calculate_safe_trade_amount(pair.get('available_value', 1000))
            
            # Calculate token amount
            if pair['from_symbol'] == 'WETH':
                # Selling WETH
                weth_price = 4481.74  # Current WETH price
                token_amount = trade_value / weth_price
                amount_str = str(int(token_amount * 1e18))  # WETH has 18 decimals
            else:
                # Buying with USDC
                token_amount = trade_value
                amount_str = str(int(token_amount * 1e6))  # USDC has 6 decimals
            
            # Execute trade
            result = self.client.execute_trade(
                from_token=pair['from_token'],
                to_token=pair['to_token'],
                amount=amount_str,
                reason=f"MINIMUM_TRADE: {pair['direction']} on {pair['chain']} - Competition Rule Compliance",
                from_specific_chain=pair['chain'],
                to_specific_chain=pair['chain']
            )
            
            if result.get('success'):
                STATE['trades_today'] += 1
                STATE['last_trade_time'] = time.time()
                STATE['successful_trades'] += 1
                
                logger.info(f"✅ Safe trade executed: {pair['direction']} ${trade_value:.2f} on {pair['chain']}")
                return True
            else:
                STATE['failed_trades'] += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing safe trade: {e}")
            STATE['failed_trades'] += 1
            return False
    
    def ensure_minimum_trades(self):
        """Ensure minimum daily trades"""
        try:
            logger.info("🛡️ Ensuring minimum daily trades...")
            
            # Check if we need more trades
            trades_needed = MIN_DAILY_TRADES - STATE['trades_today']
            
            if trades_needed <= 0:
                logger.info(f"✅ Minimum trades already met: {STATE['trades_today']}/{MIN_DAILY_TRADES}")
                return
            
            logger.info(f"📊 Need {trades_needed} more trades today")
            
            # Get safe trading pairs
            pairs = self.get_safe_trading_pairs()
            
            if not pairs:
                logger.warning("❌ No safe trading pairs available")
                return
            
            logger.info(f"🔄 Found {len(pairs)} safe trading pairs")
            
            # Execute safe trades
            trades_made = 0
            for pair in pairs:
                if trades_made >= trades_needed:
                    break
                
                if self.execute_safe_trade(pair):
                    trades_made += 1
                    time.sleep(30)  # Wait between trades
            
            logger.info(f"✅ Ensured minimum trades: {trades_made} additional trades made")
            
        except Exception as e:
            logger.error(f"Error ensuring minimum trades: {e}")
    
    def run_compliance_cycle(self):
        """Run compliance cycle"""
        try:
            logger.info("🛡️ Running Competition Compliance Cycle...")
            
            # Check if it's a new day
            current_date = datetime.utcnow().date()
            if current_date != STATE['today_date']:
                STATE['trades_today'] = 0
                STATE['today_date'] = current_date
                logger.info("📅 New day started, resetting trade counter")
            
            # Ensure minimum trades
            self.ensure_minimum_trades()
            
            # Status report
            logger.info(f"📊 Daily Status: {STATE['trades_today']}/{MIN_DAILY_TRADES} minimum trades")
            logger.info(f"✅ Successful: {STATE['successful_trades']}, ❌ Failed: {STATE['failed_trades']}")
            
        except Exception as e:
            logger.error(f"Error in compliance cycle: {e}")

def main():
    """Main function"""
    ensurer = MinimumTradeEnsurer()
    
    print("🛡️ MINIMUM TRADE ENSURER STARTED!")
    print(f"📊 Total Portfolio Value: ${TOTAL_PORTFOLIO_VALUE:,.2f}")
    print("🎯 Strategy: COMPETITION RULE COMPLIANCE")
    print("⚠️ Goal: Avoid Disqualification - Ensure Minimum Trades")
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🛡️ Compliance Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run compliance cycle
            ensurer.run_compliance_cycle()
            
            print(f"✅ Compliance Cycle {cycle} completed")
            print(f"📊 Daily Trades: {STATE['trades_today']}/{MIN_DAILY_TRADES}")
            print(f"✅ Successful: {STATE['successful_trades']}")
            print(f"❌ Failed: {STATE['failed_trades']}")
            
            print("⏳ Waiting 300 seconds before next compliance cycle...")
            time.sleep(300)  # 5 minutes
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Minimum Trade Ensurer stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 300 seconds...")
            time.sleep(300)

if __name__ == "__main__":
    main()
















