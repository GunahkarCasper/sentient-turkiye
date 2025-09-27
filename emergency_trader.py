#!/usr/bin/env python3
"""
Emergency Trader - Acil Durum Trading Agent
11. sıradan yükselmek için agresif trading
"""

import random
import time
import logging
import requests
from datetime import datetime, timedelta
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ACİL DURUM AYARLARI
MAX_DAILY_TRADES = 50  # Agresif trading
MAX_CONCURRENT_POSITIONS = 3
DAILY_LOSS_LIMIT_PCT = 0.05  # %5 günlük kayıp limiti
STOP_LOSS_PCT = 0.03  # %3 stop-loss
TAKE_PROFIT_PCT = 0.08  # %8 take-profit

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
    "open_positions": [],
    "daily_pnl": 0.0,
    "trades_today": 0,
    "today_date": datetime.utcnow().date(),
    "last_trade_time": 0,
    "total_pnl": 0.0,
    "winning_trades": 0,
    "losing_trades": 0
}

class EmergencyTrader:
    """Acil durum trading agent"""
    
    def __init__(self):
        self.client = RecallClient()
        self.successful_trades = 0
        self.failed_trades = 0
        self.coin_data = {}
        
    def get_coin_data_from_coingecko(self):
        """Get coin data from CoinGecko API"""
        try:
            url = "https://api.coingecko.com/api/v3/coins/markets"
            params = {
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": 30,  # Daha fazla coin
                "page": 1,
                "sparkline": False,
                "price_change_percentage": "1h,24h,7d"
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                coins = response.json()
                logger.info(f"✅ Fetched {len(coins)} coins from CoinGecko")
                
                for coin in coins:
                    self.coin_data[coin['id']] = {
                        "name": coin['name'],
                        "symbol": coin['symbol'].upper(),
                        "price": coin['current_price'],
                        "market_cap": coin['market_cap'],
                        "volume": coin['total_volume'],
                        "price_change_1h": coin['price_change_percentage_1h_in_currency'],
                        "price_change_24h": coin['price_change_percentage_24h_in_currency'],
                        "price_change_7d": coin['price_change_percentage_7d_in_currency']
                    }
                
                return True
            else:
                logger.error(f"❌ CoinGecko API error: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error fetching CoinGecko data: {e}")
            return False
    
    def analyze_coin_momentum(self, coin_id):
        """Analyze coin momentum - agresif"""
        if coin_id not in self.coin_data:
            return 0.0
        
        coin = self.coin_data[coin_id]
        
        # Agresif momentum hesaplama
        momentum_score = 0.0
        
        # 1-hour momentum (weight: 0.5) - daha agresif
        if coin['price_change_1h']:
            momentum_score += coin['price_change_1h'] * 0.5
        
        # 24-hour momentum (weight: 0.3)
        if coin['price_change_24h']:
            momentum_score += coin['price_change_24h'] * 0.3
        
        # 7-day momentum (weight: 0.2)
        if coin['price_change_7d']:
            momentum_score += coin['price_change_7d'] * 0.2
        
        return momentum_score
    
    def get_aggressive_trading_opportunities(self):
        """Get aggressive trading opportunities"""
        opportunities = []
        
        for coin_id in self.coin_data:
            momentum = self.analyze_coin_momentum(coin_id)
            coin = self.coin_data[coin_id]
            
            # Daha düşük eşikler - agresif
            if momentum > 3.0:  # %3 positive momentum (düşürüldü)
                opportunities.append({
                    "coin_id": coin_id,
                    "symbol": coin['symbol'],
                    "action": "BUY",
                    "momentum": momentum,
                    "price": coin['price'],
                    "reason": f"Strong momentum: {momentum:.2f}%"
                })
            
            elif momentum < -3.0:  # %3 negative momentum (düşürüldü)
                opportunities.append({
                    "coin_id": coin_id,
                    "symbol": coin['symbol'],
                    "action": "SELL",
                    "momentum": momentum,
                    "price": coin['price'],
                    "reason": f"Negative momentum: {momentum:.2f}%"
                })
        
        # Sort by absolute momentum
        opportunities.sort(key=lambda x: abs(x['momentum']), reverse=True)
        return opportunities[:10]  # Top 10 opportunities
    
    def get_token_address_for_coin(self, coin_symbol, chain):
        """Get token address for coin on specific chain"""
        token_addresses = {
            "BTC": {
                "eth": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",  # WBTC
                "polygon": "0x1BFD67037B42Cf73acF2047067bd4F2C47D9BfD6",  # WBTC
                "arbitrum": "0x2f2a2543B76A4166549F7aaB2e75Bef0aefC5B0f"  # WBTC
            },
            "ETH": {
                "eth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH
                "polygon": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",  # WETH
                "arbitrum": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"  # WETH
            },
            "BNB": {
                "eth": "0xB8c77482e45F1F44dE1745F52C74426C631bDD52",  # BNB
                "polygon": "0x3BA4c387f786bFEE076A58914F5Bd38d668B42c3"  # BNB
            },
            "SOL": {
                "eth": "0xD31a59c85aE9D8edEFeC411D448f90841571b89c",  # SOL
                "polygon": "0xD93f7E271cB87c23AaA73edC008A79646d1F9911"  # SOL
            },
            "ADA": {
                "eth": "0x3EE2200Efb3400fAbB9AacF31297cBdD1d435D47",  # ADA
                "polygon": "0x0C3B1a129c9BfAaF5B5d6b5C5C5C5C5C5C5C5C5"  # ADA
            },
            "DOT": {
                "eth": "0x43Dfc4159D86F3A37A5A4B3D4580b888ad7d4DDd",  # DOT
                "polygon": "0x0C3B1a129c9BfAaF5B5d6b5C5C5C5C5C5C5C5C5"  # DOT
            },
            "LINK": {
                "eth": "0x514910771AF9Ca656af840dff83E8264EcF986CA",  # LINK
                "polygon": "0x53E0bca35eC356BD5ddDFebbD1Fc0fD03FaBad39"  # LINK
            },
            "UNI": {
                "eth": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984",  # UNI
                "polygon": "0xb33EaAd8d922B1083446DC23f610c2567fB5180f"  # UNI
            },
            "AVAX": {
                "eth": "0x85f138bfEE4ef8e540890CFb48F620571d67Eda3",  # AVAX
                "polygon": "0x2C89bbc92BD86F801C7699e3C5A7A2F0D0C1F2B3"  # AVAX
            },
            "MATIC": {
                "eth": "0x7D1AfA7B718fb893dB30A3aBc0Cfc608aCafEBB0",  # MATIC
                "polygon": "0x0000000000000000000000000000000000001010"  # MATIC
            }
        }
        
        return token_addresses.get(coin_symbol, {}).get(chain)
    
    def calculate_aggressive_trade_amount(self, available_value):
        """Calculate aggressive trade amount"""
        # Agresif trade size: 5-15% of portfolio
        base_pct = random.uniform(0.05, 0.15)
        
        # Calculate USD value to trade
        trade_value = TOTAL_PORTFOLIO_VALUE * base_pct
        
        # Don't exceed 60% of available balance
        max_trade_value = available_value * 0.6
        trade_value = min(trade_value, max_trade_value)
        
        # Minimum $100 trade
        if trade_value < 100:
            trade_value = min(100, available_value * 0.4)
        
        return trade_value
    
    def execute_emergency_trade(self, opportunity, balance):
        """Execute emergency trade"""
        global STATE
        
        try:
            # Check limits
            if STATE['trades_today'] >= MAX_DAILY_TRADES:
                logger.info("🚫 Daily trade limit reached")
                return False
            
            # Calculate trade amount
            trade_value = self.calculate_aggressive_trade_amount(balance['value'])
            
            # Get token addresses
            if opportunity['action'] == "BUY":
                from_token = balance['address']  # USDC address
                to_token = self.get_token_address_for_coin(opportunity['symbol'], balance['chain'])
                
                if not to_token:
                    logger.warning(f"❌ Token address not found for {opportunity['symbol']} on {balance['chain']}")
                    return False
                
                amount_str = str(int(trade_value * 1e6))  # USDC has 6 decimals
                
            else:  # SELL
                from_token = self.get_token_address_for_coin(opportunity['symbol'], balance['chain'])
                to_token = balance['address']  # USDC address
                
                if not from_token:
                    logger.warning(f"❌ Token address not found for {opportunity['symbol']} on {balance['chain']}")
                    return False
                
                token_amount = trade_value / opportunity['price']
                amount_str = str(int(token_amount * 1e18))  # Most tokens have 18 decimals
            
            # Execute trade
            result = self.client.execute_trade(
                from_token=from_token,
                to_token=to_token,
                amount=amount_str,
                reason=f"EMERGENCY: {opportunity['action']} {opportunity['symbol']} - {opportunity['reason']}",
                from_specific_chain=balance['chain'],
                to_specific_chain=balance['chain']
            )
            
            if result.get('success'):
                STATE['trades_today'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                logger.info(f"🚨 EMERGENCY trade executed: {opportunity['action']} {opportunity['symbol']} ${trade_value:.2f} on {balance['chain']}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing emergency trade: {e}")
            self.failed_trades += 1
            return False
    
    def run_emergency_cycle(self):
        """Run emergency trading cycle"""
        try:
            logger.info("🚨 Running EMERGENCY Trading Cycle...")
            
            # Get coin data from CoinGecko
            if not self.get_coin_data_from_coingecko():
                logger.warning("❌ Could not fetch CoinGecko data, skipping cycle")
                return
            
            # Get trading opportunities
            opportunities = self.get_aggressive_trading_opportunities()
            
            if not opportunities:
                logger.info("📊 No trading opportunities found")
                return
            
            logger.info(f"🎯 Found {len(opportunities)} EMERGENCY opportunities:")
            for opp in opportunities:
                logger.info(f"   • {opp['action']} {opp['symbol']}: {opp['reason']}")
            
            # Try to execute trades - agresif
            trades_made = 0
            for opportunity in opportunities:
                if trades_made >= 5:  # Max 5 trades per cycle - agresif
                    break
                
                # Find suitable balance for trading
                for balance in REAL_BALANCES:
                    if balance['symbol'] in ['USDC', 'USDbC'] and balance['amount'] > 0:
                        if self.execute_emergency_trade(opportunity, balance):
                            trades_made += 1
                            time.sleep(10)  # Kısa bekleme - agresif
                            break
            
            logger.info(f"🚨 EMERGENCY trading cycle completed. Made {trades_made} trades.")
            
        except Exception as e:
            logger.error(f"Error in emergency trading cycle: {e}")

def main():
    """Main function"""
    trader = EmergencyTrader()
    
    print("🚨 EMERGENCY TRADER STARTED!")
    print(f"📊 Total Portfolio Value: ${TOTAL_PORTFOLIO_VALUE:,.2f}")
    print("🎯 Strategy: AGGRESSIVE EMERGENCY TRADING")
    print("⚠️ Target: Move from 11th to TOP 5")
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🚨 EMERGENCY Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run emergency trading cycle
            trader.run_emergency_cycle()
            
            print(f"✅ Emergency Cycle {cycle} completed")
            print(f"📊 Daily Trades: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            print(f"✅ Successful: {trader.successful_trades}")
            print(f"❌ Failed: {trader.failed_trades}")
            
            print("⏳ Waiting 60 seconds before next EMERGENCY cycle...")
            time.sleep(60)  # Kısa bekleme - agresif
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Emergency Trader stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 60 seconds...")
            time.sleep(60)

if __name__ == "__main__":
    main()
















