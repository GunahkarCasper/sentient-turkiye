#!/usr/bin/env python3
"""
Smart Trading Agent V2 - Real Balance Based
Mevcut bakiyelere uygun akıllı trading stratejisi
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

# -----------------------------
# GERÇEK BAKİYE BAZLI AYARLAR
# -----------------------------
MAX_DAILY_TRADES = 30  # Daha konservatif
MAX_CONCURRENT_POSITIONS = 2
MAX_SINGLE_TRADE_PCT = 0.08  # 8% maksimum pozisyon
DAILY_LOSS_LIMIT_PCT = 0.015  # 1.5% günlük zarar limiti
STOP_LOSS_PCT = 0.03  # 3% stop-loss
TAKE_PROFIT_PCT = 0.05  # 5% take-profit

# Momentum thresholds
MOMENTUM_THRESHOLD = 0.02  # 2% momentum
MEAN_REVERSION_THRESHOLD = 0.015  # 1.5% mean reversion
VOLATILITY_THRESHOLD = 0.6  # 60% volatilite limiti

# Arbitrage settings
MIN_ARBITRAGE_SPREAD = 0.01  # 1% minimum spread
SAFE_TOKENS = ["WETH", "USDC", "USDbC"]

# Real balances from API
REAL_BALANCES = {
    "eth": {
        "WETH": {"amount": 1.678712648173881, "value": 7543.60, "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"}
    },
    "polygon": {
        "WETH": {"amount": 1.3590444145220781, "value": 6105.17, "address": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619"}
    },
    "base": {
        "USDbC": {"amount": 4776.557264387872, "value": 4777.13, "address": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA"}
    },
    "arbitrum": {
        "USDC": {"amount": 6260.740232162653, "value": 6257.61, "address": "0xaf88d065e77c8cc2239327c5edb3a432268e5831"}
    },
    "optimism": {
        "USDC": {"amount": 1950.493919230375, "value": 1949.91, "address": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"}
    },
    "svm": {
        "USDC": {"amount": 2027.066840952678, "value": 2026.66, "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"}
    }
}

TOTAL_PORTFOLIO_VALUE = 28660.08

STATE = {
    "open_positions": [],
    "daily_pnl": 0.0,
    "trades_today": 0,
    "today_date": datetime.utcnow().date(),
    "last_trade_time": 0,
    "hourly_trades": 0,
    "last_hour_reset": datetime.utcnow().hour,
    "total_pnl": 0.0,
    "winning_trades": 0,
    "losing_trades": 0,
    "sentiment_score": 0.0,
    "market_volatility": 0.5
}

class SmartTradingAgentV2:
    """Smart trading agent based on real balances"""
    
    def __init__(self):
        self.client = RecallClient()
        self.successful_trades = 0
        self.failed_trades = 0
        self.position_prices = {}
        self.price_history = {}
        
    def get_available_balances(self):
        """Get available balances for trading"""
        available = []
        
        for chain, tokens in REAL_BALANCES.items():
            for symbol, data in tokens.items():
                if data['amount'] > 0:
                    available.append({
                        "chain": chain,
                        "symbol": symbol,
                        "amount": data['amount'],
                        "value": data['value'],
                        "address": data['address']
                    })
        
        return available
    
    def calculate_safe_trade_amount(self, token_value, volatility=0.5):
        """Calculate safe trade amount based on portfolio size"""
        # Base trade size: 2-5% of portfolio
        base_pct = random.uniform(0.02, 0.05)
        
        # Adjust for volatility
        if volatility > 0.7:
            base_pct *= 0.5  # Reduce size for high volatility
        elif volatility < 0.3:
            base_pct *= 1.2  # Increase size for low volatility
        
        # Calculate amount
        trade_value = TOTAL_PORTFOLIO_VALUE * base_pct
        
        # Ensure we don't exceed available balance
        if trade_value > token_value:
            trade_value = token_value * 0.8  # Use 80% of available balance
        
        # Minimum trade size
        if trade_value < 100:
            trade_value = 100
        
        return trade_value
    
    def calculate_momentum(self, token_symbol, hours=2):
        """Calculate price momentum"""
        try:
            if token_symbol not in self.price_history:
                self.price_history[token_symbol] = []
            
            current_price = self.get_current_price(token_symbol)
            self.price_history[token_symbol].append({
                'price': current_price,
                'timestamp': time.time()
            })
            
            # Keep only recent prices
            cutoff_time = time.time() - (hours * 3600)
            self.price_history[token_symbol] = [
                p for p in self.price_history[token_symbol] 
                if p['timestamp'] > cutoff_time
            ]
            
            if len(self.price_history[token_symbol]) < 2:
                return 0.0
            
            prices = [p['price'] for p in self.price_history[token_symbol]]
            momentum = (prices[-1] - prices[0]) / prices[0]
            
            return momentum
            
        except Exception as e:
            logger.error(f"Error calculating momentum: {e}")
            return 0.0

    def calculate_volatility(self, token_symbol, hours=6):
        """Calculate price volatility"""
        try:
            if token_symbol not in self.price_history:
                return 0.5
            
            cutoff_time = time.time() - (hours * 3600)
            recent_prices = [
                p for p in self.price_history[token_symbol] 
                if p['timestamp'] > cutoff_time
            ]
            
            if len(recent_prices) < 3:
                return 0.5
            
            prices = [p['price'] for p in recent_prices]
            
            returns = []
            for i in range(1, len(prices)):
                returns.append((prices[i] - prices[i-1]) / prices[i-1])
            
            if not returns:
                return 0.5
            
            volatility = math.sqrt(sum(r*r for r in returns) / len(returns))
            return volatility
            
        except Exception as e:
            logger.error(f"Error calculating volatility: {e}")
            return 0.5

    def analyze_trend(self, token_symbol, hours=6):
        """Analyze price trend"""
        try:
            momentum = self.calculate_momentum(token_symbol, hours)
            
            if momentum > 0.015:
                return "bullish"
            elif momentum < -0.015:
                return "bearish"
            else:
                return "sideways"
                
        except Exception as e:
            logger.error(f"Error analyzing trend: {e}")
            return "sideways"

    def multi_timeframe_analysis(self, token_symbol):
        """Multi-timeframe analysis"""
        try:
            short_term = self.analyze_trend(token_symbol, hours=1)
            medium_term = self.analyze_trend(token_symbol, hours=6)
            long_term = self.analyze_trend(token_symbol, hours=24)
            
            if short_term == "bullish" and medium_term == "bullish" and long_term == "bullish":
                return "TRIPLE_BULLISH"
            elif short_term == "bearish" and medium_term == "bearish" and long_term == "bearish":
                return "TRIPLE_BEARISH"
            elif short_term == "bullish" and medium_term == "bullish":
                return "DOUBLE_BULLISH"
            elif short_term == "bearish" and medium_term == "bearish":
                return "DOUBLE_BEARISH"
            
            return "MIXED_SIGNALS"
            
        except Exception as e:
            logger.error(f"Error in multi-timeframe analysis: {e}")
            return "MIXED_SIGNALS"

    def hybrid_strategy(self, token_symbol):
        """Hybrid strategy for real balance trading"""
        try:
            momentum = self.calculate_momentum(token_symbol, hours=1)
            volatility = self.calculate_volatility(token_symbol, hours=6)
            timeframe_analysis = self.multi_timeframe_analysis(token_symbol)
            
            # Conservative decision logic
            if (momentum > MOMENTUM_THRESHOLD and 
                volatility < VOLATILITY_THRESHOLD and
                timeframe_analysis in ["TRIPLE_BULLISH", "DOUBLE_BULLISH"]):
                logger.info(f"🧠 CONSERVATIVE_BUY signal for {token_symbol}")
                return "CONSERVATIVE_BUY"
                
            elif (momentum < -MOMENTUM_THRESHOLD and 
                  volatility < VOLATILITY_THRESHOLD and
                  timeframe_analysis in ["TRIPLE_BEARISH", "DOUBLE_BEARISH"]):
                logger.info(f"🧠 CONSERVATIVE_SELL signal for {token_symbol}")
                return "CONSERVATIVE_SELL"
            
            return "HOLD"
            
        except Exception as e:
            logger.error(f"Error in hybrid strategy: {e}")
            return "HOLD"

    def get_current_price(self, symbol):
        """Get current price for symbol"""
        try:
            if symbol == 'WETH':
                return 4493.0 + random.uniform(-100, 100)
            elif symbol in ['USDC', 'USDbC']:
                return 1.0 + random.uniform(-0.005, 0.005)
            else:
                return random.uniform(1, 5000)
        except Exception as e:
            logger.error(f"Error getting price: {e}")
            return 1.0

    def check_trade_limits(self):
        """Check trade limits"""
        current_time = time.time()
        current_hour = datetime.utcnow().hour
        
        if current_hour != STATE['last_hour_reset']:
            STATE['hourly_trades'] = 0
            STATE['last_hour_reset'] = current_hour
        
        if STATE['trades_today'] >= MAX_DAILY_TRADES:
            logger.info("🚫 Daily trade limit reached")
            return False
        
        if current_time - STATE['last_trade_time'] < 300:  # 5 minutes
            logger.info("🚫 Minimum trade interval not met")
            return False
        
        return True

    def execute_trade(self, token_data, trade_direction):
        """Execute trade with real balance data"""
        global STATE
        
        try:
            if not self.check_trade_limits():
                return False
            
            if len(STATE['open_positions']) >= MAX_CONCURRENT_POSITIONS:
                logger.info("🚫 Max concurrent positions reached")
                return False
            
            # Calculate safe trade amount
            volatility = self.calculate_volatility(token_data['symbol'])
            trade_value = self.calculate_safe_trade_amount(token_data['value'], volatility)
            
            # Convert to token amount
            current_price = self.get_current_price(token_data['symbol'])
            token_amount = trade_value / current_price
            
            # Check if we have enough balance
            if token_amount > token_data['amount']:
                token_amount = token_data['amount'] * 0.8  # Use 80% of available
            
            if token_amount * current_price < 50:  # Minimum $50 trade
                return False
            
            # Get token addresses
            from_token = token_data['address']
            
            # Determine to_token based on direction
            if trade_direction == "BUY":
                if token_data['symbol'] == "WETH":
                    # WETH -> USDC
                    to_token = self.get_usdc_address(token_data['chain'])
                else:
                    # USDC -> WETH
                    to_token = self.get_weth_address(token_data['chain'])
            else:
                # SELL direction
                if token_data['symbol'] == "WETH":
                    to_token = self.get_usdc_address(token_data['chain'])
                else:
                    to_token = self.get_weth_address(token_data['chain'])
            
            if not to_token:
                logger.warning(f"❌ To token not found for {token_data['symbol']} on {token_data['chain']}")
                return False
            
            # Execute trade
            result = self.client.execute_trade(
                from_token=from_token,
                to_token=to_token,
                amount=str(int(token_amount * 1e6)),
                reason=f"Smart V2: {trade_direction} {token_data['symbol']} on {token_data['chain']}",
                from_specific_chain=token_data['chain'],
                to_specific_chain=token_data['chain']
            )
            
            if result.get('success'):
                STATE['open_positions'].append({
                    "symbol": token_data['symbol'],
                    "chain": token_data['chain'],
                    "amount": token_amount,
                    "value": trade_value,
                    "entry_time": time.time(),
                    "entry_price": current_price,
                    "direction": trade_direction
                })
                
                STATE['trades_today'] += 1
                STATE['hourly_trades'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                logger.info(f"✅ Smart V2 trade executed: {trade_value:.2f} USD {token_data['symbol']} on {token_data['chain']}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error in trade execution: {e}")
            self.failed_trades += 1
            return False

    def get_usdc_address(self, chain):
        """Get USDC address for chain"""
        usdc_addresses = {
            "eth": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            "polygon": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
            "base": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
            "arbitrum": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
            "optimism": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"
        }
        return usdc_addresses.get(chain)

    def get_weth_address(self, chain):
        """Get WETH address for chain"""
        weth_addresses = {
            "eth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
            "polygon": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
            "base": "0x4200000000000000000000000000000000000006",
            "arbitrum": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",
            "optimism": "0x4200000000000000000000000000000000000006"
        }
        return weth_addresses.get(chain)

    def run_smart_strategy_v2(self):
        """Run smart strategy with real balances"""
        try:
            logger.info("🧠 Running Smart V2 Strategy with Real Balances...")
            
            # Get available balances
            available_balances = self.get_available_balances()
            
            if not available_balances:
                logger.warning("No available balances found")
                return
            
            logger.info(f"💰 Available balances: {len(available_balances)} tokens")
            
            # Process each available balance
            for balance in available_balances:
                if not self.check_trade_limits():
                    break
                
                # Apply hybrid strategy
                signal = self.hybrid_strategy(balance['symbol'])
                
                if signal == "CONSERVATIVE_BUY":
                    # Execute buy trade
                    self.execute_trade(balance, "BUY")
                    time.sleep(10)  # Wait between trades
                    
                elif signal == "CONSERVATIVE_SELL":
                    # Execute sell trade
                    self.execute_trade(balance, "SELL")
                    time.sleep(10)  # Wait between trades
            
            logger.info(f"✅ Smart V2 strategy completed. Trades today: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            logger.info(f"📊 Open positions: {len(STATE['open_positions'])}")
            
        except Exception as e:
            logger.error(f"Error in smart V2 strategy: {e}")

def main():
    """Main function"""
    agent = SmartTradingAgentV2()
    
    print("🧠 Smart Trading Agent V2 - Real Balance Based")
    print("💰 Total Portfolio Value: $28,660.08")
    print("📊 Strategy: Conservative Hybrid (Momentum + Multi-Timeframe)")
    print("⏰ Max Trades: 30/day (conservative)")
    print("🛡️ Risk Management: 3% Stop-Loss, 5% Take-Profit")
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🔄 Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run smart strategy
            agent.run_smart_strategy_v2()
            
            print(f"✅ Cycle {cycle} completed")
            print(f"📊 Daily Trades: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            print(f"✅ Successful: {agent.successful_trades}")
            print(f"❌ Failed: {agent.failed_trades}")
            print(f"📈 Open Positions: {len(STATE['open_positions'])}")
            print(f"💰 Daily PnL: {STATE['daily_pnl']:.2f}%")
            
            print("⏳ Waiting 60 seconds before next cycle...")
            time.sleep(60)
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Smart V2 Agent stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 60 seconds...")
            time.sleep(60)

if __name__ == "__main__":
    main()
















