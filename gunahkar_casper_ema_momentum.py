#!/usr/bin/env python3
"""
Gunahkar Casper - EMA + Momentum Trade Bot
Cursor-ready, JSON config + runTick + TradeExecutor tek dosya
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

class GunahkarCasperEMAMomentum:
    """Gunahkar Casper - EMA + Momentum Trade Bot with technical indicators"""
    
    # JSON config + prompt
    AGENT_CONFIG = {
        "agentName": "Gunahkar Casper",
        "description": "Gunahkar Casper is a Recall Network trading agent focused on portfolio growth using disciplined risk management and hybrid trend/momentum strategies.",
        "config": {
            "maxDailyTrades": 12,
            "cooldownSeconds": 90,
            "stopLossPercent": 5,
            "takeProfitPercent": 10,
            "maxTokenExposure": 25,
            "portfolioAllocation": {"stable": 40, "majors": 30, "opportunities": 30},
            "chains": ["Ethereum", "Arbitrum", "Base", "SVM"],
            "emaPeriod": 21,
            "momentumPeriod": 10,
            "minProfitPercent": 3,
            "maxSlippagePercent": 2
        },
        "tickIntervalSeconds": 60,
        "prompt": """You are Gunahkar Casper, a Recall Network trading agent.
Your goal is to optimize portfolio growth using the following rules:

1. Risk Management:
  - Max exposure per token: 25%
  - Stop Loss: -5%
  - Take Profit: +10%
  - Limit daily trades: 10-15
  - Cooldown between trades: 60-120 sec

2. Portfolio Allocation:
  - 40% stablecoins (USDC)
  - 30% majors (WETH, WBTC)
  - 30% opportunities (trend/hype tokens)
  - Diversify across chains: Ethereum, Arbitrum, Base, SVM

3. Strategy:
  - Trend + Momentum based (EMA21 + momentum10)
  - Only open positions with clear signals
  - Trim / rebalance after large sales
  - Reinvest profit intelligently
  - Avoid excessive rotation and overtrading

4. Execution:
  - Monitor market and portfolio continuously
  - Adapt position size based on volatility
  - Minimize transaction costs & slippage

Instructions:
  - Evaluate market data every 30-60 sec
  - Generate Buy, Sell, Hold recommendations
  - Include rationale for each trade
  - Respect all risk and allocation rules"""
    }
    
    def __init__(self):
        """Initialize the EMA + Momentum Bot"""
        self.portfolio_manager = PortfolioManager()
        
        # Bot state
        self.last_trade_timestamp = 0
        self.daily_trades_count = 0
        self.daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Price history for indicators
        self.price_history = {}
        self.max_history_length = 100  # Increased for better indicator accuracy
        
        # Load additional config from file if exists
        self.load_external_config()
        
        logger.info(f"🚀 {self.AGENT_CONFIG['agentName']} EMA + Momentum Bot initialized!")
        logger.info(f"📊 Config: {self.AGENT_CONFIG['config']}")
        logger.info(f"🎯 Strategy: EMA{self.AGENT_CONFIG['config'].get('emaPeriod', 21)} + Momentum{self.AGENT_CONFIG['config'].get('momentumPeriod', 10)}")
    
    def load_external_config(self):
        """Load additional configuration from portfolio_config.json"""
        try:
            with open('portfolio_config.json', 'r') as f:
                external_config = json.load(f)
                
                # Merge external config with internal config
                if 'riskManagement' in external_config:
                    self.AGENT_CONFIG['config'].update(external_config['riskManagement'])
                
                if 'strategy' in external_config:
                    self.AGENT_CONFIG['config'].update(external_config['strategy'])
                
                if 'tickIntervalSeconds' in external_config:
                    self.AGENT_CONFIG['tickIntervalSeconds'] = external_config['tickIntervalSeconds']
                
                logger.info("✅ External config loaded successfully")
                
        except FileNotFoundError:
            logger.warning("portfolio_config.json not found, using default config")
    
    def reset_daily_counters(self):
        """Reset daily trade counters at midnight"""
        now = datetime.now()
        if now.date() > self.daily_reset_time.date():
            self.daily_trades_count = 0
            self.daily_reset_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
            logger.info("🔄 Daily trade counters reset")
    
    def calculate_ema(self, prices: List[float], period: int = 21) -> List[float]:
        """Calculate Exponential Moving Average using technical indicators approach"""
        if len(prices) < period:
            return [prices[-1]] if prices else []
        
        alpha = 2 / (period + 1)
        ema_values = [prices[0]]  # First value is the first price
        
        for price in prices[1:]:
            ema = alpha * price + (1 - alpha) * ema_values[-1]
            ema_values.append(ema)
        
        return ema_values
    
    def calculate_momentum(self, prices: List[float], period: int = 10) -> List[float]:
        """Calculate momentum indicator using technical indicators approach"""
        if len(prices) < period:
            return []
        
        momentum_values = []
        for i in range(period, len(prices)):
            momentum = ((prices[i] - prices[i - period]) / prices[i - period]) * 100
            momentum_values.append(momentum)
        
        return momentum_values
    
    def calculate_indicators(self, market_data: Dict) -> List[Dict]:
        """Calculate EMA and momentum indicators for all tokens using technical approach"""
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
            ema_period = self.AGENT_CONFIG['config'].get('emaPeriod', 21)
            momentum_period = self.AGENT_CONFIG['config'].get('momentumPeriod', 10)
            
            ema_values = self.calculate_ema(prices, ema_period)
            momentum_values = self.calculate_momentum(prices, momentum_period)
            
            if not ema_values or not momentum_values:
                continue
            
            latest_ema = ema_values[-1]
            latest_momentum = momentum_values[-1]
            current_price = prices[-1]
            
            # Generate signal based on technical indicators
            signal = self.generate_signal(current_price, latest_ema, latest_momentum, symbol)
            
            signals.append({
                'symbol': symbol,
                'chain': chain,
                'price': current_price,
                'ema': latest_ema,
                'momentum': latest_momentum,
                'signal': signal,
                'strength': abs(latest_momentum),  # Signal strength based on momentum
                'rationale': self.generate_rationale(current_price, latest_ema, latest_momentum, symbol, signal),
                'price_history_length': len(prices),
                'ema_values_count': len(ema_values),
                'momentum_values_count': len(momentum_values)
            })
        
        return signals
    
    def generate_signal(self, price: float, ema: float, momentum: float, symbol: str) -> str:
        """Generate trading signal based on technical indicators"""
        # Skip stablecoins for momentum trading
        if symbol in ['USDC', 'USDbC']:
            return 'HOLD'
        
        # Trend + momentum logic (as in the JavaScript version)
        if price > ema and momentum > 0:
            return 'BUY'
        elif price < ema and momentum < 0:
            return 'SELL'
        else:
            return 'HOLD'
    
    def generate_rationale(self, price: float, ema: float, momentum: float, symbol: str, signal: str) -> str:
        """Generate detailed trading rationale based on technical indicators"""
        if signal == 'BUY':
            return f"BUY {symbol}: Price (${price:.4f}) > EMA (${ema:.4f}), Momentum: {momentum:.2f}% (bullish trend + momentum)"
        elif signal == 'SELL':
            return f"SELL {symbol}: Price (${price:.4f}) < EMA (${ema:.4f}), Momentum: {momentum:.2f}% (bearish trend + momentum)"
        else:
            return f"HOLD {symbol}: No clear signal - Price: ${price:.4f}, EMA: ${ema:.4f}, Momentum: {momentum:.2f}%"
    
    def validate_signal(self, signal: Dict, market_data: Dict) -> bool:
        """Validate if signal should be executed"""
        now = time.time()
        
        # Reset daily counters if needed
        self.reset_daily_counters()
        
        # Check cooldown
        if now - self.last_trade_timestamp < self.AGENT_CONFIG['config'].get('cooldownSeconds', 90):
            logger.info(f"⏰ Cooldown active for {signal['symbol']}")
            return False
        
        # Check daily trade limit
        if self.daily_trades_count >= self.AGENT_CONFIG['config'].get('maxDailyTrades', 12):
            logger.info(f"🚫 Daily trade limit reached ({self.daily_trades_count})")
            return False
        
        # Check signal strength
        if signal.get('strength', 0) < 1.0:  # Weak signal
            logger.info(f"📉 Weak signal for {signal['symbol']} (strength: {signal.get('strength', 0):.2f})")
            return False
        
        # Check portfolio exposure
        if self.check_exposure_limit(signal['symbol'], market_data):
            logger.info(f"⚠️ Exposure limit reached for {signal['symbol']}")
            return False
        
        # Check if we have enough data for reliable indicators
        if signal.get('price_history_length', 0) < 30:
            logger.info(f"📊 Insufficient price history for {signal['symbol']} ({signal.get('price_history_length', 0)} data points)")
            return False
        
        return True
    
    def check_exposure_limit(self, symbol: str, market_data: Dict) -> bool:
        """Check if token exposure is within limits"""
        total_value = market_data.get('total_value', 0)
        if total_value == 0:
            return False
        
        token_value = 0
        for token in market_data.get('tokens', []):
            if token.get('token') == symbol:
                token_value += token.get('value', 0)
        
        exposure_percent = (token_value / total_value) * 100
        max_exposure = self.AGENT_CONFIG['config'].get('maxTokenExposure', 25)
        
        return exposure_percent >= max_exposure
    
    def execute_signal(self, signal: Dict) -> bool:
        """Execute trading signal"""
        try:
            symbol = signal['symbol']
            signal_type = signal['signal']
            rationale = signal.get('rationale', '')
            
            logger.info(f"🎯 Executing {signal_type} signal for {symbol}")
            logger.info(f"📊 {rationale}")
            logger.info(f"📈 Price: ${signal['price']:.4f}, EMA: ${signal['ema']:.4f}, Momentum: {signal['momentum']:.2f}%")
            logger.info(f"📊 Data: {signal.get('price_history_length', 0)} prices, {signal.get('ema_values_count', 0)} EMA, {signal.get('momentum_values_count', 0)} Momentum")
            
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
        """Main runTick function - runs every interval"""
        try:
            logger.info(f"🔄 {self.AGENT_CONFIG['agentName']} EMA + Momentum Bot Tick - {datetime.now().strftime('%H:%M:%S')}")
            
            # Get market data (MarketDataProvider equivalent)
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            if not portfolio_data.get('success'):
                logger.error("Failed to get portfolio data")
                return
            
            # Calculate indicators
            trade_signals = self.calculate_indicators(portfolio_data)
            
            logger.info(f"📊 Calculated {len(trade_signals)} signals")
            
            # Process signals
            executed_trades = 0
            for signal in trade_signals:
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
        """Start the bot with periodic runTick execution"""
        logger.info(f"🚀 Starting {self.AGENT_CONFIG['agentName']} EMA + Momentum Bot...")
        logger.info(f"⏰ Tick interval: {self.AGENT_CONFIG['tickIntervalSeconds']} seconds")
        logger.info(f"📊 Max daily trades: {self.AGENT_CONFIG['config'].get('maxDailyTrades', 12)}")
        logger.info(f"⏱️ Cooldown: {self.AGENT_CONFIG['config'].get('cooldownSeconds', 90)} seconds")
        logger.info(f"🎯 Strategy: EMA{self.AGENT_CONFIG['config'].get('emaPeriod', 21)} + Momentum{self.AGENT_CONFIG['config'].get('momentumPeriod', 10)}")
        logger.info(f"📈 Price history length: {self.max_history_length} data points")
        
        try:
            while True:
                self.run_tick()
                time.sleep(self.AGENT_CONFIG['tickIntervalSeconds'])
        except KeyboardInterrupt:
            logger.info("🛑 Bot stopped by user")
        except Exception as e:
            logger.error(f"❌ Bot crashed: {e}")

# Export runTick function for Cursor integration
def runTick():
    """Export function for Cursor integration"""
    bot = GunahkarCasperEMAMomentum()
    bot.run_tick()

if __name__ == "__main__":
    bot = GunahkarCasperEMAMomentum()
    bot.start()









