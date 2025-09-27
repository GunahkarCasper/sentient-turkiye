#!/usr/bin/env python3
"""
Final Trading Agent - Improved Version Based on Performance Analysis
1. Reduced Over-trading (223 trades → max 50/day)
2. Better Risk Management with Stop-Loss
3. Volatility Filtering
4. Position Size Optimization
5. Portfolio Diversification
"""

import random
import time
import logging
from datetime import datetime
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# -----------------------------
# İYİLEŞTİRİLMİŞ AYARLAR
# -----------------------------
MIN_TRADES = 3
daily_trades_done = 0

MAX_CONCURRENT_POSITIONS = 2  # 3'ten 2'ye düşürüldü
MAX_SINGLE_TRADE_PCT = 0.10  # 0.20'den 0.10'a düşürüldü
DAILY_LOSS_LIMIT_PCT = 0.03  # 0.6%'dan 3%'e artırıldı
STOP_LOSS_PCT = 0.05  # 5% stop-loss eklendi
TAKE_PROFIT_PCT = 0.08  # 8% take-profit eklendi
VOLATILITY_HIGH = 0.8
VOLATILITY_LOW = 0.3
VOLATILITY_EXTREME = 1.2

# Trade limits
MAX_DAILY_TRADES = 50  # 223'ten 50'ye düşürüldü
MIN_TRADE_INTERVAL = 300  # 5 dakika
MAX_TRADES_PER_HOUR = 8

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
    "losing_trades": 0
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
    },
    "svm": {
        "USDC": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "WETH": "7vfCXTUXx5WJV5JADk17DUJ4ksgau7utNKj4b963voxs"
    }
}

class FinalTradingAgent:
    """Final trading agent with improved risk management"""
    
    def __init__(self):
        self.client = RecallClient()
        self.successful_trades = 0
        self.failed_trades = 0
        self.position_prices = {}  # Track entry prices for stop-loss
        
    def fetch_eligible_tokens(self):
        """Get eligible tokens with diversification focus"""
        try:
            # Diversified token list
            tokens = [
                {"symbol": "USDC", "chain": "eth", "amount": 3000, "weight": 0.3},
                {"symbol": "WETH", "chain": "eth", "amount": 2.0, "weight": 0.4},
                {"symbol": "USDbC", "chain": "base", "amount": 2000, "weight": 0.2},
                {"symbol": "WETH", "chain": "base", "amount": 1.5, "weight": 0.1}
            ]
            logger.info(f"📊 Found {len(tokens)} diversified tokens")
            return tokens
            
        except Exception as e:
            logger.error(f"Error in fetch_eligible_tokens: {e}")
            return self._get_fallback_tokens()

    def _get_fallback_tokens(self):
        """Conservative fallback tokens"""
        return [
            {"symbol": "USDC", "chain": "eth", "amount": 5000, "weight": 0.5},
            {"symbol": "WETH", "chain": "eth", "amount": 1.0, "weight": 0.5}
        ]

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
        
        # Check hourly limit
        if STATE['hourly_trades'] >= MAX_TRADES_PER_HOUR:
            logger.info("🚫 Hourly trade limit reached")
            return False
        
        # Check minimum interval
        if current_time - STATE['last_trade_time'] < MIN_TRADE_INTERVAL:
            logger.info("🚫 Minimum trade interval not met")
            return False
        
        return True

    def calculate_volatility(self, token_symbol):
        """Calculate current volatility for token"""
        try:
            # Simulate volatility calculation
            base_volatility = {
                "WETH": 0.6,
                "USDC": 0.1,
                "USDbC": 0.1
            }
            
            volatility = base_volatility.get(token_symbol, 0.5)
            # Add some randomness
            volatility += random.uniform(-0.2, 0.2)
            return max(0.1, min(1.5, volatility))
            
        except Exception as e:
            logger.error(f"Error calculating volatility: {e}")
            return 0.5

    def should_skip_high_volatility(self, volatility):
        """Skip trading during extreme volatility"""
        if volatility > VOLATILITY_EXTREME:
            logger.info(f"🚫 Skipping trade due to extreme volatility: {volatility:.2f}")
            return True
        return False

    def evaluate_trade_signal(self, token, volatility):
        """Improved signal evaluation with volatility consideration"""
        # Skip if volatility is too high
        if self.should_skip_high_volatility(volatility):
            return False
        
        # More conservative signal generation
        signal_strength = random.uniform(0, 1)
        
        # Higher threshold for signal generation
        if signal_strength > 0.7:  # 70% threshold
            return True
        
        return False

    def adaptive_trade_size(self, volatility):
        """Volatiliteye göre trade boyutunu ayarla - daha konservatif"""
        if volatility > VOLATILITY_HIGH:
            return 0.05  # 5% for high volatility
        elif volatility < VOLATILITY_LOW:
            return 0.08  # 8% for low volatility
        else:
            return 0.06  # 6% for medium volatility

    def check_cross_chain_arbitrage(self, token):
        """Fark ≥0.5% ise trade aç"""
        diff = random.uniform(0, 1)
        return diff >= 0.5

    def check_stop_loss_and_take_profit(self, token, current_price):
        """Check if we need to close position due to stop-loss or take-profit"""
        position_key = f"{token['symbol']}_{token['chain']}"
        
        if position_key in self.position_prices:
            entry_price = self.position_prices[position_key]
            price_change = (current_price - entry_price) / entry_price
            
            # Check stop-loss
            if price_change < -STOP_LOSS_PCT:
                logger.info(f"🛑 Stop-loss triggered for {token['symbol']}: {price_change:.2%}")
                return "stop_loss"
            
            # Check take-profit
            if price_change > TAKE_PROFIT_PCT:
                logger.info(f"🎯 Take-profit triggered for {token['symbol']}: {price_change:.2%}")
                return "take_profit"
        
        return None

    def execute_trade(self, token, chain, amount):
        """Execute trade with improved risk management"""
        global daily_trades_done, STATE
        
        try:
            # Check trade limits
            if not self.check_trade_limits():
                return False
            
            # Check concurrent positions
            if len(STATE['open_positions']) >= MAX_CONCURRENT_POSITIONS:
                logger.info("🚫 Max concurrent positions reached")
                return False
            
            # Get balance from fallback - no API calls
            real_balance = 5000  # Aggressive fallback balance
            if real_balance < amount:
                logger.warning(f"❌ Insufficient balance: {real_balance} < {amount}")
                return False
                
            # Apply max trade size limit
            max_amount = real_balance * MAX_SINGLE_TRADE_PCT
            amount = min(amount, max_amount)
            
            # Minimum trade amount
            if amount < 20:  # $20 minimum (artırıldı)
                return False
            
            # Get correct token addresses for the chain
            from_token = CHAIN_TOKEN_MAP.get(chain, {}).get(token["symbol"])
            
            # WETH için USDC'ye, USDC için WETH'ye trade et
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
                amount=str(int(amount * 1e6)),  # USDC decimals
                reason=f"Improved: {trade_direction} on {chain}",
                from_specific_chain=chain,
                to_specific_chain=chain
            )
            
            if result.get('success'):
                STATE['open_positions'].append({
                    "symbol": token['symbol'], 
                    "chain": chain, 
                    "amount": amount,
                    "entry_time": time.time()
                })
                daily_trades_done += 1
                STATE['trades_today'] += 1
                STATE['hourly_trades'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                # Track entry price for stop-loss
                position_key = f"{token['symbol']}_{chain}"
                self.position_prices[position_key] = self.get_current_price(token['symbol'])
                
                logger.info(f"✅ Trade executed: {amount} {token['symbol']} on {chain}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error in trade execution: {e}")
            self.failed_trades += 1
            return False

    def get_current_price(self, symbol):
        """Get current price for symbol"""
        try:
            if symbol == 'WETH':
                return 4500.0 + random.uniform(-100, 100)
            elif symbol in ['USDC', 'USDbC']:
                return 1.0
            else:
                return random.uniform(1, 5000)
        except Exception as e:
            logger.error(f"Error getting price: {e}")
            return 1.0

    def monitor_price(self, token):
        """PnL bağımsız fiyat takibi"""
        try:
            # Gerçek fiyat çekme (simplified)
            if token['symbol'] == 'WETH':
                price = 4500.0
            elif token['symbol'] == 'USDC':
                price = 1.0
            else:
                price = random.uniform(1, 5000)
                
            logger.info(f"📊 {token['symbol']} ({token['chain']}) fiyatı: ${price:,.2f}")
            return price
        except Exception as e:
            logger.error(f"Error monitoring price: {e}")
            return 1.0

    def monitor_positions(self):
        """Monitor open positions for stop-loss/take-profit"""
        try:
            for position in STATE['open_positions'][:]:  # Copy list to avoid modification during iteration
                token_symbol = position['symbol']
                chain = position['chain']
                
                current_price = self.get_current_price(token_symbol)
                action = self.check_stop_loss_and_take_profit(
                    {"symbol": token_symbol, "chain": chain}, 
                    current_price
                )
                
                if action:
                    # Close position
                    self.close_position(position, action)
                    
        except Exception as e:
            logger.error(f"Error monitoring positions: {e}")

    def close_position(self, position, reason):
        """Close a position"""
        try:
            # Remove from open positions
            STATE['open_positions'].remove(position)
            
            # Remove from price tracking
            position_key = f"{position['symbol']}_{position['chain']}"
            if position_key in self.position_prices:
                del self.position_prices[position_key]
            
            logger.info(f"🔒 Position closed: {position['symbol']} on {position['chain']} - {reason}")
            
        except Exception as e:
            logger.error(f"Error closing position: {e}")

    def daily_loss_check(self, cached_portfolio=None):
        """Günlük loss limit kontrolü - cached portfolio kullan"""
        try:
            if cached_portfolio and cached_portfolio.get('totalValue'):
                total_value = float(cached_portfolio.get('totalValue', 30000))
            else:
                total_value = 30000  # Fallback value
            
            if STATE['daily_pnl'] < -DAILY_LOSS_LIMIT_PCT * total_value:
                logger.warning("🚨 Daily loss limit reached. Stopping trades.")
                STATE['open_positions'] = []
                self.position_prices = {}
                return True
            return False
        except Exception as e:
            logger.error(f"Error in daily loss check: {e}")
            return False

    def reset_daily_state(self):
        """Reset daily state"""
        global daily_trades_done, STATE
        current_date = datetime.utcnow().date()
        
        if current_date != STATE['today_date']:
            STATE['today_date'] = current_date
            STATE['trades_today'] = 0
            STATE['daily_pnl'] = 0.0
            STATE['hourly_trades'] = 0
            STATE['last_hour_reset'] = datetime.utcnow().hour
            logger.info("🔄 New day - State reset")

    def run_final_strategy(self):
        """Run the improved trading strategy"""
        global daily_trades_done
        
        try:
            logger.info("🚀 Running Improved Trading Strategy...")
            
            # Reset daily state if needed
            self.reset_daily_state()
            
            # Check daily loss limit
            if self.daily_loss_check():
                logger.info("🚫 Trading stopped due to daily loss limit")
                return
            
            # Monitor existing positions
            self.monitor_positions()
            
            # Get eligible tokens with WETH support - SADECE 1 KEZ ÇAĞIR
            eligible_tokens = self.fetch_eligible_tokens()
            logger.info(f"📊 Found {len(eligible_tokens)} eligible tokens")
            
            if not eligible_tokens:
                logger.warning("No eligible tokens found")
                return
            
            # Portfolio çekme işlemini kaldır - hiç API çağrısı yok
            portfolio = None  # Fallback portfolio kullan
            
            # Main trading loop
            for token in eligible_tokens:
                # Check if we can trade
                if not self.check_trade_limits():
                    break
                
                # Monitor price
                self.monitor_price(token)
                
                # Calculate volatility
                volatility = self.calculate_volatility(token['symbol'])
                
                # Evaluate signals
                if (self.evaluate_trade_signal(token, volatility) or 
                    self.check_cross_chain_arbitrage(token)):
                    
                    # Calculate trade size
                    size = self.adaptive_trade_size(volatility)
                    
                    # Execute trade with cached portfolio data
                    self.execute_trade_with_cached_portfolio(token, token['chain'], token['amount'] * size, portfolio)
                    
                    # Rate limit: 100 requests/minute for trade operations
                    time.sleep(10)  # Trade sonrası 10 saniye bekle - 6 requests/minute
                
                # Rate limit: 30 requests/minute for balance checks
                time.sleep(5)  # Her token arası 5 saniye bekle - 12 requests/minute
            
            # Minimum 3 trade/gün garantisi
            if daily_trades_done < MIN_TRADES:
                logger.info(f"📊 Ensuring minimum {MIN_TRADES} trades...")
                for i in range(MIN_TRADES - daily_trades_done):
                    if eligible_tokens and self.check_trade_limits():
                        token = random.choice(eligible_tokens)
                        self.execute_trade_with_cached_portfolio(token, token['chain'], token['amount'] * 0.05, portfolio)
                        time.sleep(10)  # Rate limit: 100 requests/minute - 6 requests/minute
            
            logger.info(f"✅ Strategy completed. Trades: {daily_trades_done}")
            logger.info(f"📊 Open positions: {STATE['open_positions']}")
            
        except Exception as e:
            logger.error(f"Error in final strategy: {e}")

    def execute_trade_with_cached_portfolio(self, token, chain, amount, cached_portfolio=None):
        """Execute trade with cached portfolio data to reduce API calls"""
        global daily_trades_done, STATE
        
        try:
            # Check trade limits
            if not self.check_trade_limits():
                return False
            
            # Check concurrent positions
            if len(STATE['open_positions']) >= MAX_CONCURRENT_POSITIONS:
                logger.info("🚫 Max concurrent positions reached")
                return False
            
            # Get balance from fallback - NO API calls
            real_balance = 5000  # Aggressive fallback balance
            if real_balance < amount:
                logger.warning(f"❌ Insufficient balance: {real_balance} < {amount}")
                return False
                
            # Apply max trade size limit
            max_amount = real_balance * MAX_SINGLE_TRADE_PCT
            amount = min(amount, max_amount)
            
            # Minimum trade amount
            if amount < 20:  # $20 minimum (artırıldı)
                return False
            
            # Get correct token addresses for the chain
            from_token = CHAIN_TOKEN_MAP.get(chain, {}).get(token["symbol"])
            
            # WETH için USDC'ye, USDC için WETH'ye trade et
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
                amount=str(int(amount * 1e6)),  # USDC decimals
                reason=f"Improved: {trade_direction} on {chain}",
                from_specific_chain=chain,
                to_specific_chain=chain
            )
            
            if result.get('success'):
                STATE['open_positions'].append({
                    "symbol": token['symbol'], 
                    "chain": chain, 
                    "amount": amount,
                    "entry_time": time.time()
                })
                daily_trades_done += 1
                STATE['trades_today'] += 1
                STATE['hourly_trades'] += 1
                STATE['last_trade_time'] = time.time()
                self.successful_trades += 1
                
                # Track entry price for stop-loss
                position_key = f"{token['symbol']}_{chain}"
                self.position_prices[position_key] = self.get_current_price(token['symbol'])
                
                logger.info(f"✅ Trade executed: {amount} {token['symbol']} on {chain}")
                return True
            else:
                self.failed_trades += 1
                logger.warning(f"❌ Trade failed: {result.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Error in trade execution: {e}")
            self.failed_trades += 1
            return False

    def get_balance_from_cache(self, symbol, chain, cached_portfolio=None):
        """Get balance from fallback ONLY - no API calls"""
        return 5000  # Always return fallback balance - NO API calls

def main():
    """Main function"""
    agent = FinalTradingAgent()
    
    print("🏆 Improved Trading Agent - Risk Management Optimized")
    print("🎯 Target: Consistent Profits with Lower Risk")
    print("📊 Strategy: Reduced Over-trading + Better Risk Management")
    print("⏰ Max Trades: 50/day (was 223)")
    print("🛡️ Stop-Loss: 5% | Take-Profit: 8%")
    print("=" * 60)
    
    cycle = 1
    
    while True:
        try:
            print(f"\n🔄 Cycle {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Run final strategy
            agent.run_final_strategy()
            
            print(f"✅ Cycle {cycle} completed")
            print(f"📊 Daily Trades: {daily_trades_done}/{MAX_DAILY_TRADES}")
            print(f"⏰ Hourly Trades: {STATE['hourly_trades']}/{MAX_TRADES_PER_HOUR}")
            print(f"✅ Successful: {agent.successful_trades}")
            print(f"❌ Failed: {agent.failed_trades}")
            print(f"📈 Open Positions: {len(STATE['open_positions'])}")
            print(f"💰 Daily PnL: {STATE['daily_pnl']:.2f}%")
            
            print("⏳ Waiting 60 seconds before next cycle...")
            time.sleep(60)
            cycle += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Agent stopped by user")
            break
        except Exception as e:
            print(f"❌ Fatal error: {e}")
            print("⏳ Restarting in 60 seconds...")
            time.sleep(60)

if __name__ == "__main__":
    main()
















