#!/usr/bin/env python3
"""
Gunahkar Casper - Active Bot Template
Bu kod, JSON config ve prompt'a dayalı olarak aktif trade yapar.
"""

import time
import logging
import json
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GunahkarCasperBot:
    """Gunahkar Casper Trading Bot with advanced indicators"""
    
    def __init__(self):
        """Initialize the bot with configuration"""
        self.portfolio_manager = PortfolioManager()
        
        # Load configuration
        try:
            with open('portfolio_config.json', 'r') as f:
                config = json.load(f)
                self.config = config.get('riskManagement', {})
                self.strategy = config.get('strategy', {})
                self.agent_name = config.get('agentName', 'Gunahkar Casper')
                self.tick_interval = config.get('tickIntervalSeconds', 60)
        except FileNotFoundError:
            logger.warning("portfolio_config.json not found, using default config")
            self.config = {
                "maxDailyTrades": 12,
                "cooldownSeconds": 90,
                "stopLossPercent": 5,
                "takeProfitPercent": 10,
                "maxTokenExposure": 25,
                "minProfitPercent": 3,
                "maxSlippagePercent": 2
            }
            self.strategy = {
                "emaPeriod": 21,
                "momentumPeriod": 10,
                "portfolioAllocation": {
                    "stable": 40,
                    "majors": 30,
                    "opportunities": 30
                },
                "chains": ["Ethereum", "Arbitrum", "Base", "SVM"]
            }
            self.agent_name = 'Gunahkar Casper'
            self.tick_interval = 60
        
        # Trading state
        self.last_trade_timestamp = 0
        self.daily_trades_count = 0
        self.daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Price history for indicators
        self.price_history = {}
        self.max_history_length = 50
        
        logger.info(f"🚀 {self.agent_name} Bot initialized successfully!")
        logger.info(f"📊 Config: {self.config}")
        logger.info(f"🎯 Strategy: {self.strategy}")
    
    def reset_daily_counters(self):
        """Reset daily trade counters at midnight"""
        now = datetime.now()
        if now.date() > self.daily_reset_time.date():
            self.daily_trades_count = 0
            self.daily_reset_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
            logger.info("🔄 Daily trade counters reset")
    
    def calculate_ema(self, prices: List[float], period: int = 21) -> float:
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return prices[-1] if prices else 0
        
        alpha = 2 / (period + 1)
        ema = prices[0]
        
        for price in prices[1:]:
            ema = alpha * price + (1 - alpha) * ema
        
        return ema
    
    def calculate_momentum(self, prices: List[float], period: int = 10) -> float:
        """Calculate momentum indicator"""
        if len(prices) < period:
            return 0
        
        current_price = prices[-1]
        past_price = prices[-period]
        
        return ((current_price - past_price) / past_price) * 100
    
    def calculate_indicators(self, market_data: Dict) -> List[Dict]:
        """Calculate EMA and momentum indicators for all tokens"""
        signals = []
        
        for token_info in market_data.get('tokens', []):
            symbol = token_info.get('token', '')
            price = token_info.get('price', 0)
            chain = token_info.get('chain', '')
            
            if not symbol or not price:
                continue
            
            # Update price history
            key = f"{symbol}_{chain}"
            if key not in self.price_history:
                self.price_history[key] = []
            
            self.price_history[key].append(price)
            
            # Keep only recent prices
            if len(self.price_history[key]) > self.max_history_length:
                self.price_history[key] = self.price_history[key][-self.max_history_length:]
            
            # Calculate indicators
            prices = self.price_history[key]
            ema = self.calculate_ema(prices, self.strategy.get('emaPeriod', 21))
            momentum = self.calculate_momentum(prices, self.strategy.get('momentumPeriod', 10))
            
            # Generate signal based on indicators
            signal = self.generate_signal(price, ema, momentum, symbol)
            
            signals.append({
                'symbol': symbol,
                'chain': chain,
                'price': price,
                'ema': ema,
                'momentum': momentum,
                'signal': signal,
                'strength': abs(momentum)  # Signal strength based on momentum
            })
        
        return signals
    
    def generate_signal(self, price: float, ema: float, momentum: float, symbol: str) -> str:
        """Generate trading signal based on indicators"""
        # Skip stablecoins for momentum trading
        if symbol in ['USDC', 'USDbC']:
            return 'HOLD'
        
        # EMA trend signal
        ema_trend = 'BULLISH' if price > ema else 'BEARISH'
        
        # Momentum signal
        if momentum > 2:  # Strong positive momentum
            momentum_signal = 'BUY'
        elif momentum < -2:  # Strong negative momentum
            momentum_signal = 'SELL'
        else:
            momentum_signal = 'HOLD'
        
        # Combine signals
        if ema_trend == 'BULLISH' and momentum_signal == 'BUY':
            return 'BUY'
        elif ema_trend == 'BEARISH' and momentum_signal == 'SELL':
            return 'SELL'
        else:
            return 'HOLD'
    
    def validate_signal(self, signal: Dict, portfolio_data: Dict) -> bool:
        """Validate if signal should be executed"""
        now = time.time()
        
        # Reset daily counters if needed
        self.reset_daily_counters()
        
        # Check cooldown
        if now - self.last_trade_timestamp < self.config.get('cooldownSeconds', 90):
            logger.info(f"⏰ Cooldown active for {signal['symbol']}")
            return False
        
        # Check daily trade limit
        if self.daily_trades_count >= self.config.get('maxDailyTrades', 12):
            logger.info(f"🚫 Daily trade limit reached ({self.daily_trades_count})")
            return False
        
        # Check signal strength
        if signal.get('strength', 0) < 1.0:  # Weak signal
            logger.info(f"📉 Weak signal for {signal['symbol']} (strength: {signal.get('strength', 0):.2f})")
            return False
        
        # Check portfolio exposure
        if self.check_exposure_limit(signal['symbol'], portfolio_data):
            logger.info(f"⚠️ Exposure limit reached for {signal['symbol']}")
            return False
        
        return True
    
    def check_exposure_limit(self, symbol: str, portfolio_data: Dict) -> bool:
        """Check if token exposure is within limits"""
        total_value = portfolio_data.get('total_value', 0)
        if total_value == 0:
            return False
        
        token_value = 0
        for token in portfolio_data.get('tokens', []):
            if token.get('token') == symbol:
                token_value += token.get('value', 0)
        
        exposure_percent = (token_value / total_value) * 100
        max_exposure = self.config.get('maxTokenExposure', 25)
        
        return exposure_percent >= max_exposure
    
    def execute_signal(self, signal: Dict) -> bool:
        """Execute trading signal"""
        try:
            symbol = signal['symbol']
            signal_type = signal['signal']
            
            logger.info(f"🎯 Executing {signal_type} signal for {symbol}")
            logger.info(f"📊 Price: ${signal['price']:.4f}, EMA: ${signal['ema']:.4f}, Momentum: {signal['momentum']:.2f}%")
            
            # Execute trade through portfolio manager
            if signal_type == 'BUY':
                # Create buy order
                order = {
                    'type': 'buy_usdc_small',
                    'symbol': symbol,
                    'amount_usd': 0.0001  # Small amount for safety
                }
                
                result = self.portfolio_manager._execute_buy_usdc_small_order(order)
                
                if result:
                    self.last_trade_timestamp = time.time()
                    self.daily_trades_count += 1
                    logger.info(f"✅ BUY executed successfully for {symbol}")
                    return True
                else:
                    logger.warning(f"❌ BUY failed for {symbol}")
                    return False
            
            elif signal_type == 'SELL':
                # For now, we'll skip sell orders to be conservative
                logger.info(f"⏸️ SELL signal skipped for {symbol} (conservative mode)")
                return False
            
            else:  # HOLD
                logger.info(f"⏸️ HOLD signal for {symbol}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error executing signal: {e}")
            return False
    
    def rebalance_portfolio(self):
        """Rebalance portfolio after large trades"""
        try:
            logger.info("🔄 Rebalancing portfolio...")
            
            # Get current holdings
            holdings = self.portfolio_manager.get_holdings()
            if not holdings:
                logger.warning("No holdings found for rebalancing")
                return
            
            # Get rebalancing orders
            orders = self.portfolio_manager.get_rebalancing_orders(holdings)
            
            if orders:
                logger.info(f"📋 Found {len(orders)} rebalancing orders")
                self.portfolio_manager.execute_rebalancing(orders)
            else:
                logger.info("✅ Portfolio is already balanced")
                
        except Exception as e:
            logger.error(f"❌ Error during rebalancing: {e}")
    
    def run_tick(self):
        """Main tick function - runs every interval"""
        try:
            logger.info(f"🔄 {self.agent_name} Bot Tick - {datetime.now().strftime('%H:%M:%S')}")
            
            # Get market data
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            if not portfolio_data.get('success'):
                logger.error("Failed to get portfolio data")
                return
            
            # Calculate indicators
            signals = self.calculate_indicators(portfolio_data)
            
            # Process signals
            executed_trades = 0
            for signal in signals:
                if signal['signal'] != 'HOLD' and self.validate_signal(signal, portfolio_data):
                    if self.execute_signal(signal):
                        executed_trades += 1
                        # Add delay between trades
                        time.sleep(2)
            
            logger.info(f"📈 Tick complete: {executed_trades} trades executed")
            
            # Rebalance if needed
            if executed_trades > 0:
                self.rebalance_portfolio()
            
        except Exception as e:
            logger.error(f"❌ Error in run_tick: {e}")
    
    def start(self):
        """Start the bot"""
        logger.info(f"🚀 Starting {self.agent_name} Bot...")
        logger.info(f"⏰ Tick interval: {self.tick_interval} seconds")
        logger.info(f"📊 Max daily trades: {self.config.get('maxDailyTrades', 12)}")
        logger.info(f"⏱️ Cooldown: {self.config.get('cooldownSeconds', 90)} seconds")
        
        try:
            while True:
                self.run_tick()
                time.sleep(self.tick_interval)
        except KeyboardInterrupt:
            logger.info("🛑 Bot stopped by user")
        except Exception as e:
            logger.error(f"❌ Bot crashed: {e}")

if __name__ == "__main__":
    bot = GunahkarCasperBot()
    bot.start()









