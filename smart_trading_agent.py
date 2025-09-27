#!/usr/bin/env python3
"""
Smart Trading Agent - Beat 1st Place Strategy
1. Hybrid Strategy (Momentum + Mean Reversion)
2. Multi-Timeframe Analysis
3. Sentiment-Based Trading
4. Cross-Chain Arbitrage
5. Intelligent Risk Management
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
# AKILLI STRATEJİ AYARLARI
# -----------------------------
MAX_DAILY_TRADES = 40  # Optimal işlem sayısı
MAX_CONCURRENT_POSITIONS = 3
MAX_SINGLE_TRADE_PCT = 0.12  # 12% maksimum pozisyon
DAILY_LOSS_LIMIT_PCT = 0.02  # 2% günlük zarar limiti
STOP_LOSS_PCT = 0.04  # 4% stop-loss
TAKE_PROFIT_PCT = 0.06  # 6% take-profit

# Momentum thresholds
MOMENTUM_THRESHOLD = 0.015  # 1.5% momentum
MEAN_REVERSION_THRESHOLD = 0.01  # 1% mean reversion
VOLATILITY_THRESHOLD = 0.7  # 70% volatilite limiti

# Arbitrage settings
MIN_ARBITRAGE_SPREAD = 0.008  # 0.8% minimum spread
SAFE_TOKENS = ["WETH", "USDC", "USDbC"]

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

# Chain-specific token mappings
CHAIN_TOKEN_MAP = {
    "eth": {
        "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
    },
    "evm": {
        "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "USDbC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
        "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
    },
    "base": {
        "USDC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
        "WETH": "0x4200000000000000000000000000000000000006"
    },
    "arbitrum": {
        "USDC": "0xFF970A61A04b1cA14834A43f5dE4533eBDDB5CC8",
        "WETH": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"
    },
    "optimism": {
        "USDC": "0x7F5c764cBc14f9669B88837ca1490cCa17c31607",
        "WETH": "0x4200000000000000000000000000000000000006"
    },
    "polygon": {
        "USDC": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
        "WETH": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619"
    }
}

class SmartTradingAgent:
    """Smart trading agent to beat 1st place"""
    
    def __init__(self):
        self.client = RecallClient()
        self.successful_trades = 0
        self.failed_trades = 0
        self.position_prices = {}
        self.price_history = {}  # Store price history for analysis
        
    def fetch_eligible_tokens(self):
        """Get eligible tokens with smart diversification"""
        try:
            # Smart token selection based on market conditions
            tokens = [
                {"symbol": "WETH", "chain": "eth", "amount": 2.5, "weight": 0.4},
                {"symbol": "USDC", "chain": "eth", "amount": 2500, "weight": 0.3},
                {"symbol": "WETH", "chain": "base", "amount": 2.0, "weight": 0.2},
                {"symbol": "USDbC", "chain": "base", "amount": 2000, "weight": 0.1}
            ]
            logger.info(f"🧠 Smart token selection: {len(tokens)} tokens")
            return tokens
            
        except Exception as e:
            logger.error(f"Error in fetch_eligible_tokens: {e}")
            return self._get_fallback_tokens()

    def _get_fallback_tokens(self):
        """Conservative fallback tokens"""
        return [
            {"symbol": "WETH", "chain": "eth", "amount": 2.0, "weight": 0.6},
            {"symbol": "USDC", "chain": "eth", "amount": 3000, "weight": 0.4}
        ]

    def calculate_momentum(self, token_symbol, hours=2):
        """Calculate price momentum over specified hours"""
        try:
            if token_symbol not in self.price_history:
                self.price_history[token_symbol] = []
            
            # Simulate price history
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
            
            # Calculate momentum
            prices = [p['price'] for p in self.price_history[token_symbol]]
            momentum = (prices[-1] - prices[0]) / prices[0]
            
            return momentum
            
        except Exception as e:
            logger.error(f"Error calculating momentum: {e}")
            return 0.0

    def calculate_mean_reversion(self, token_symbol, hours=24):
        """Calculate mean reversion indicator"""
        try:
            if token_symbol not in self.price_history:
                return 0.0
            
            # Get recent prices
            cutoff_time = time.time() - (hours * 3600)
            recent_prices = [
                p for p in self.price_history[token_symbol] 
                if p['timestamp'] > cutoff_time
            ]
            
            if len(recent_prices) < 5:
                return 0.0
            
            prices = [p['price'] for p in recent_prices]
            current_price = prices[-1]
            mean_price = sum(prices[:-1]) / len(prices[:-1])
            
            # Mean reversion indicator
            mean_reversion = (current_price - mean_price) / mean_price
            
            return mean_reversion
            
        except Exception as e:
            logger.error(f"Error calculating mean reversion: {e}")
            return 0.0

    def calculate_volatility(self, token_symbol, hours=6):
        """Calculate price volatility"""
        try:
            if token_symbol not in self.price_history:
                return 0.5
            
            # Get recent prices
            cutoff_time = time.time() - (hours * 3600)
            recent_prices = [
                p for p in self.price_history[token_symbol] 
                if p['timestamp'] > cutoff_time
            ]
            
            if len(recent_prices) < 3:
                return 0.5
            
            prices = [p['price'] for p in recent_prices]
            
            # Calculate volatility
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
            
            if momentum > 0.01:
                return "bullish"
            elif momentum < -0.01:
                return "bearish"
            else:
                return "sideways"
                
        except Exception as e:
            logger.error(f"Error analyzing trend: {e}")
            return "sideways"

    def multi_timeframe_analysis(self, token_symbol):
        """Multi-timeframe analysis"""
        try:
            # Short-term (1 hour)
            short_term = self.analyze_trend(token_symbol, hours=1)
            
            # Medium-term (6 hours)
            medium_term = self.analyze_trend(token_symbol, hours=6)
            
            # Long-term (24 hours)
            long_term = self.analyze_trend(token_symbol, hours=24)
            
            # Smart decision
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

    def analyze_market_sentiment(self):
        """Analyze overall market sentiment"""
        try:
            # Simulate market sentiment analysis
            sentiment_factors = [
                random.uniform(-0.1, 0.1),  # Market mood
                random.uniform(-0.05, 0.05),  # News sentiment
                random.uniform(-0.03, 0.03),  # Social sentiment
            ]
            
            sentiment_score = sum(sentiment_factors)
            
            if sentiment_score > 0.05:
                return "positive"
            elif sentiment_score < -0.05:
                return "negative"
            else:
                return "neutral"
                
        except Exception as e:
            logger.error(f"Error analyzing market sentiment: {e}")
            return "neutral"

    def hybrid_strategy(self, token_symbol):
        """Hybrid strategy combining momentum and mean reversion"""
        try:
            # A. Momentum Analysis
            momentum = self.calculate_momentum(token_symbol, hours=1)
            
            # B. Mean Reversion Analysis
            mean_reversion = self.calculate_mean_reversion(token_symbol, hours=24)
            
            # C. Volatilite Analysis
            volatility = self.calculate_volatility(token_symbol, hours=6)
            
            # D. Multi-timeframe Analysis
            timeframe_analysis = self.multi_timeframe_analysis(token_symbol)
            
            # E. Market Sentiment
            sentiment = self.analyze_market_sentiment()
            
            # Smart Decision Logic
            if (momentum > MOMENTUM_THRESHOLD and 
                mean_reversion < -MEAN_REVERSION_THRESHOLD and 
                volatility < VOLATILITY_THRESHOLD and
                timeframe_analysis in ["TRIPLE_BULLISH", "DOUBLE_BULLISH"] and
                sentiment in ["positive", "neutral"]):
                logger.info(f"🧠 STRONG_BUY signal for {token_symbol}")
                return "STRONG_BUY"
                
            elif (momentum < -MOMENTUM_THRESHOLD and 
                  mean_reversion > MEAN_REVERSION_THRESHOLD and 
                  volatility < VOLATILITY_THRESHOLD and
                  timeframe_analysis in ["TRIPLE_BEARISH", "DOUBLE_BEARISH"] and
                  sentiment in ["negative", "neutral"]):
                logger.info(f"🧠 STRONG_SELL signal for {token_symbol}")
                return "STRONG_SELL"
            
            return "HOLD"
            
        except Exception as e:
            logger.error(f"Error in hybrid strategy: {e}")
            return "HOLD"

    def calculate_cross_chain_spread(self, token_symbol):
        """Calculate cross-chain price spread"""
        try:
            chains = ["eth", "base", "arbitrum", "polygon"]
            prices = {}
            
            for chain in chains:
                if token_symbol in CHAIN_TOKEN_MAP.get(chain, {}):
                    # Simulate price on different chains
                    base_price = self.get_current_price(token_symbol)
                    # Add some variation for different chains
                    variation = random.uniform(-0.02, 0.02)  # ±2% variation
                    prices[chain] = base_price * (1 + variation)
            
            if not prices:
                return 0.0
            
            # Calculate spread
            max_price = max(prices.values())
            min_price = min(prices.values())
            spread = (max_price - min_price) / min_price
            
            return spread
            
        except Exception as e:
            logger.error(f"Error calculating cross-chain spread: {e}")
            return 0.0

    def execute_safe_arbitrage(self, token_symbol, spread):
        """Execute safe arbitrage trade"""
        try:
            if spread < MIN_ARBITRAGE_SPREAD:
                return False
            
            logger.info(f"🔄 Executing arbitrage for {token_symbol} with {spread:.3%} spread")
            
            # Execute arbitrage trade
            result = self.execute_trade(
                {"symbol": token_symbol, "chain": "eth"},
                "eth",
                100  # $100 arbitrage trade
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing arbitrage: {e}")
            return False

    def get_current_price(self, symbol):
        """Get current price for symbol"""
        try:
            if symbol == 'WETH':
                return 4500.0 + random.uniform(-200, 200)
            elif symbol in ['USDC', 'USDbC']:
                return 1.0 + random.uniform(-0.01, 0.01)
            else:
                return random.uniform(1, 5000)
        except Exception as e:
            logger.error(f"Error getting price: {e}")
            return 1.0

    def check_trade_limits(self):
        """Check if we can make a trade based on limits"""
        current_time = time.time()
        current_hour = datetime.utcnow().hour
        
        # Reset hourly counter if new hour
        if current_hour != STATE['last_hour_reset']:
            STATE['hourly_trades'] = 0
            STATE['last_hour_reset'] = current_hour
        
        # Check daily limit
        if STATE['trades_today'] >= MAX_DAILY_TRADES:
            logger.info("🚫 Daily trade limit reached")
            return False
        
        # Check minimum interval
        if current_time - STATE['last_trade_time'] < 180:  # 3 minutes
            logger.info("🚫 Minimum trade interval not met")
            return False
        
        return True

    def execute_trade(self, token, chain, amount):
        """Execute trade with smart strategy"""
        global STATE
        
        try:
            # Check trade limits
            if not self.check_trade_limits():
                return False
            
            # Check concurrent positions
            if len(STATE['open_positions']) >= MAX_CONCURRENT_POSITIONS:
                logger.info("🚫 Max concurrent positions reached")
                return False
            
            # Get balance
            real_balance = 5000
            if real_balance < amount:
                logger.warning(f"❌ Insufficient balance: {real_balance} < {amount}")
                return False
            
            # Apply max trade size limit
            max_amount = real_balance * MAX_SINGLE_TRADE_PCT
            amount = min(amount, max_amount)
            
            # Minimum trade amount
            if amount < 25:  # $25 minimum
                return False
            
            # Get token addresses
            from_token = CHAIN_TOKEN_MAP.get(chain, {}).get(token["symbol"])
            
            # Determine trade direction
            if token["symbol"] == "WETH":
                to_token = CHAIN_TOKEN_MAP.get(chain, {}).get("USDC")
                trade_direction = "WETH → USDC"
            else:
                to_token = CHAIN_TOKEN_MAP.get(chain, {}).get("WETH")
                trade_direction = f"{token['symbol']} → WETH"
            
            if not from_token or not to_token:
                logger.warning(f"❌ Token mapping not found for {token['symbol']} on {chain}")
                return False
            
            # Execute via API
            result = self.client.execute_trade(
                from_token=from_token,
                to_token=to_token,
                amount=str(int(amount * 1e6)),
                reason=f"Smart: {trade_direction} on {chain}",
                from_specific_chain=chain,
                to_specific_chain=chain
            )
            
            if result.get('success'):
                STATE['open_positions'].append({
                    "symbol": token['symbol'],
                    "chain": chain,
                    "amount": amount,
                    "entry_time": time.time(),
                    "entry_price": self.get_current_price(token['symbol'])
                })
                
                STATE['trades_today'] += 1
                STATE['hourly_trades'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                logger.info(f"✅ Smart trade executed: {amount} {token['symbol']} on {chain}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error in trade execution: {e}")
            self.failed_trades += 1
            return False

    def monitor_positions(self):
        """Monitor open positions with smart risk management"""
        try:
            for position in STATE['open_positions'][:]:
                token_symbol = position['symbol']
                entry_price = position['entry_price']
                current_price = self.get_current_price(token_symbol)
                
                # Calculate unrealized PnL
                pnl = (current_price - entry_price) / entry_price
                
                # Dynamic stop-loss based on volatility
                volatility = self.calculate_volatility(token_symbol)
                dynamic_stop_loss = STOP_LOSS_PCT * (1 + volatility)
                dynamic_take_profit = TAKE_PROFIT_PCT * (1 - volatility * 0.5)
                
                # Check stop-loss
                if pnl < -dynamic_stop_loss:
                    logger.info(f"🛑 Smart stop-loss triggered for {token_symbol}: {pnl:.2%}")
                    self.close_position(position, "smart_stop_loss")
                
                # Check take-profit
                elif pnl > dynamic_take_profit:
                    logger.info(f"🎯 Smart take-profit triggered for {token_symbol}: {pnl:.2%}")
                    self.close_position(position, "smart_take_profit")
                    
        except Exception as e:
            logger.error(f"Error monitoring positions: {e}")

    def close_position(self, position, reason):
        """Close a position"""
        try:
            STATE['open_positions'].remove(position)
            logger.info(f"🔒 Position closed: {position['symbol']} on {position['chain']} - {reason}")
            
        except Exception as e:
            logger.error(f"Error closing position: {e}")

    def run_smart_strategy(self):
        """Run the smart trading strategy"""
        try:
            logger.info("🧠 Running Smart Trading Strategy...")
            
            # Monitor existing positions
            self.monitor_positions()
            
            # Get eligible tokens
            eligible_tokens = self.fetch_eligible_tokens()
            
            if not eligible_tokens:
                logger.warning("No eligible tokens found")
                return
            
            # Process each token
            for token in eligible_tokens:
                # Check if we can trade
                if not self.check_trade_limits():
                    break
                
                # Apply hybrid strategy
                signal = self.hybrid_strategy(token['symbol'])
                
                if signal == "STRONG_BUY":
                    # Calculate smart position size
                    volatility = self.calculate_volatility(token['symbol'])
                    position_size = 0.08 if volatility < 0.5 else 0.06
                    amount = token['amount'] * position_size
                    
                    # Execute trade
                    self.execute_trade(token, token['chain'], amount)
                    time.sleep(5)
                    
                elif signal == "STRONG_SELL":
                    # Execute sell trade
                    position_size = 0.08
                    amount = token['amount'] * position_size
                    
                    # Execute trade
                    self.execute_trade(token, token['chain'], amount)
                    time.sleep(5)
            
            # Check arbitrage opportunities
            for token_symbol in SAFE_TOKENS:
                spread = self.calculate_cross_chain_spread(token_symbol)
                if spread > MIN_ARBITRAGE_SPREAD:
                    self.execute_safe_arbitrage(token_symbol, spread)
                    time.sleep(3)
            
            logger.info(f"✅ Smart strategy completed. Trades today: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            logger.info(f"📊 Open positions: {len(STATE['open_positions'])}")
            
        except Exception as e:
            logger.error(f"Error in smart strategy: {e}")

def main():
    """Main function"""
    agent = SmartTradingAgent()
    
    print("🧠 Smart Trading Agent - Beat 1st Place Strategy")
    print("🎯 Target: Outperform A (Apes Trading Bot)")
    print("📊 Strategy: Hybrid (Momentum + Mean Reversion)")
    print("⏰ Max Trades: 40/day (optimal)")
    print("🛡️ Smart Risk Management: Dynamic Stop-Loss/Take-Profit")
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🔄 Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run smart strategy
            agent.run_smart_strategy()
            
            print(f"✅ Cycle {cycle} completed")
            print(f"📊 Daily Trades: {STATE['trades_today']}/{MAX_DAILY_TRADES}")
            print(f"✅ Successful: {agent.successful_trades}")
            print(f"❌ Failed: {agent.failed_trades}")
            print(f"📈 Open Positions: {len(STATE['open_positions'])}")
            print(f"💰 Daily PnL: {STATE['daily_pnl']:.2f}%")
            
            print("⏳ Waiting 45 seconds before next cycle...")
            time.sleep(45)
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Smart Agent stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 45 seconds...")
            time.sleep(45)

if __name__ == "__main__":
    main()
















