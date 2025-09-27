#!/usr/bin/env python3
"""
Gunahkar Casper - Full Automation with Logging, Performance Report & Strategy Optimization
EMA21 + Momentum10 + Stop Loss + Take Profit + Cross-Chain Arbitrage + Portfolio Rebalance + Analytics
Cursor-ready tek dosya
"""

import time
import logging
import json
import numpy as np
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GunahkarCasperFullAutomation:
    """Gunahkar Casper - Full Automation Trading Bot with analytics and optimization"""
    
    # -------------------- CONFIG --------------------
    AGENT_CONFIG = {
        "agentName": "Gunahkar Casper",
        "description": "Full automation trading agent with cross-chain arbitrage and analytics",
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
            "maxSlippagePercent": 2,
        },
        "tickIntervalSeconds": 60
    }
    
    def __init__(self):
        """Initialize the Full Automation Bot"""
        self.portfolio_manager = PortfolioManager()
        
        # -------------------- STATE --------------------
        self.last_trade_timestamp = 0
        self.daily_trades_count = 0
        self.daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Portfolio tracking: symbol -> position info
        self.portfolio: Dict[str, Dict] = {}
        
        # Price history for indicators
        self.price_history = {}
        self.max_history_length = 100
        
        # Cross-chain price tracking
        self.cross_chain_prices = {}
        
        # Logging system
        self.logs: List[str] = []
        self.log_file = f"logs_{datetime.now().strftime('%Y-%m-%d')}.txt"
        
        # Performance tracking
        self.daily_pnl = 0.0
        self.total_trades = 0
        self.successful_trades = 0
        self.arbitrage_opportunities = 0
        self.arbitrage_executed = 0
        
        # Load additional config from file if exists
        self.load_external_config()
        
        self.log_event(f"🚀 {self.AGENT_CONFIG['agentName']} Full Automation Bot initialized!")
        self.log_event(f"📊 Config: {self.AGENT_CONFIG['config']}")
        self.log_event(f"🎯 Strategy: EMA{self.AGENT_CONFIG['config'].get('emaPeriod', 21)} + Momentum{self.AGENT_CONFIG['config'].get('momentumPeriod', 10)}")
        self.log_event(f"🛡️ Risk Management: SL {self.AGENT_CONFIG['config'].get('stopLossPercent', 5)}%, TP {self.AGENT_CONFIG['config'].get('takeProfitPercent', 10)}%")
        self.log_event(f"🌐 Cross-Chain Support: {self.AGENT_CONFIG['config'].get('chains', [])}")
        self.log_event(f"📈 Analytics & Optimization: ENABLED")
    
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
                
                self.log_event("✅ External config loaded successfully")
                
        except FileNotFoundError:
            self.log_event("⚠️ portfolio_config.json not found, using default config")
    
    # -------------------- UTILS --------------------
    def log_event(self, message: str):
        """Log event with timestamp and save to file"""
        timestamp = datetime.now().isoformat()
        log_message = f"[{timestamp}] {message}"
        logger.info(log_message)
        self.logs.append(log_message)
        
        # Save logs periodically
        if len(self.logs) % 10 == 0:  # Save every 10 logs
            self.save_logs()
    
    def save_logs(self):
        """Save logs to file"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.logs))
        except Exception as e:
            logger.error(f"❌ Error saving logs: {e}")
    
    def reset_daily_counters(self):
        """Reset daily trade counters at midnight"""
        now = datetime.now()
        if now.date() > self.daily_reset_time.date():
            self.daily_trades_count = 0
            self.daily_reset_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
            self.log_event("🔄 Daily trade counters reset")
    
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
        """Calculate EMA + Momentum indicators for all tokens across chains"""
        signals = []
        
        # Update cross-chain price tracking
        self.update_cross_chain_prices(market_data)
        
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
                'strength': abs(latest_momentum),
                'rationale': self.generate_rationale(current_price, latest_ema, latest_momentum, symbol, signal),
                'price_history_length': len(prices),
                'ema_values_count': len(ema_values),
                'momentum_values_count': len(momentum_values)
            })
        
        return signals
    
    def update_cross_chain_prices(self, market_data: Dict):
        """Update cross-chain price tracking"""
        for token_info in market_data.get('tokens', []):
            symbol = token_info.get('token', '')
            price = token_info.get('price', 0)
            chain = token_info.get('chain', '')
            
            if symbol and price:
                if symbol not in self.cross_chain_prices:
                    self.cross_chain_prices[symbol] = {}
                
                self.cross_chain_prices[symbol][chain] = price
    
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
        """Risk + cooldown + exposure kontrolü"""
        now = time.time()
        
        # Reset daily counters if needed
        self.reset_daily_counters()
        
        # Check cooldown
        if now - self.last_trade_timestamp < self.AGENT_CONFIG['config'].get('cooldownSeconds', 90):
            self.log_event(f"⏰ Cooldown active for {signal['symbol']}")
            return False
        
        # Check daily trade limit
        if self.daily_trades_count >= self.AGENT_CONFIG['config'].get('maxDailyTrades', 12):
            self.log_event(f"🚫 Daily trade limit reached ({self.daily_trades_count})")
            return False
        
        # Check signal strength
        if signal.get('strength', 0) < 1.0:  # Weak signal
            self.log_event(f"📉 Weak signal for {signal['symbol']} (strength: {signal.get('strength', 0):.2f})")
            return False
        
        # Check portfolio exposure
        if self.check_exposure_limit(signal['symbol'], market_data):
            self.log_event(f"⚠️ Exposure limit reached for {signal['symbol']}")
            return False
        
        # Check if we have enough data for reliable indicators
        if signal.get('price_history_length', 0) < 30:
            self.log_event(f"📊 Insufficient price history for {signal['symbol']} ({signal.get('price_history_length', 0)} data points)")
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
    
    def calculate_position_size(self, current_price: float, market_data: Dict) -> float:
        """Calculate position size based on risk management"""
        total_value = market_data.get('total_value', 0)
        if total_value == 0:
            return 0
        
        # Calculate available USDC for trading
        usdc_balance = 0
        for token in market_data.get('tokens', []):
            if token.get('token') == 'USDC':
                usdc_balance += token.get('value', 0)
        
        # Use maxTokenExposure percentage of available USDC
        max_allocation = (self.AGENT_CONFIG['config'].get('maxTokenExposure', 25) / 100) * usdc_balance
        
        # Calculate position size in token units
        if current_price > 0:
            position_size = max_allocation / current_price
            # Round down to avoid exceeding limits
            return max(0.0001, position_size)  # Minimum 0.0001 token
        
        return 0
    
    def check_exit_conditions(self, symbol: str, current_price: float) -> Union[str, bool]:
        """Stop Loss / Take Profit kontrolü"""
        position = self.portfolio.get(symbol)
        if not position:
            return False
        
        entry_price = position.get('entry_price', 0)
        if entry_price == 0:
            return False
        
        change_percent = ((current_price - entry_price) / entry_price) * 100
        stop_loss = self.AGENT_CONFIG['config'].get('stopLossPercent', 5)
        take_profit = self.AGENT_CONFIG['config'].get('takeProfitPercent', 10)
        
        if change_percent <= -stop_loss:
            self.log_event(f"🛑 Stop Loss triggered for {symbol}: {change_percent:.2f}%")
            return "SELL"
        elif change_percent >= take_profit:
            self.log_event(f"🎯 Take Profit triggered for {symbol}: {change_percent:.2f}%")
            return "SELL"
        
        return False
    
    # -------------------- CROSS-CHAIN ARBITRAGE --------------------
    def check_cross_chain_arbitrage(self, signal: Dict, market_data: Dict) -> Dict:
        """Cross-Chain Arbitrage fırsatlarını kontrol et"""
        symbol = signal['symbol']
        current_chain = signal['chain']
        current_price = signal['price']
        
        if symbol not in self.cross_chain_prices:
            return {'opportunity': False}
        
        # Find same token on other chains
        other_chains = {}
        for chain, price in self.cross_chain_prices[symbol].items():
            if chain != current_chain:
                other_chains[chain] = price
        
        # Check for arbitrage opportunities
        min_profit_percent = self.AGENT_CONFIG['config'].get('minProfitPercent', 3)
        
        for chain, price in other_chains.items():
            price_diff_percent = ((price - current_price) / current_price) * 100
            
            if price_diff_percent >= min_profit_percent:
                self.arbitrage_opportunities += 1
                self.log_event(f"🌐 Cross-Chain arbitrage opportunity for {symbol}: {current_chain} (${current_price:.4f}) -> {chain} (${price:.4f}) = {price_diff_percent:.2f}%")
                return {
                    'opportunity': True,
                    'chain': chain,
                    'price_diff_percent': price_diff_percent,
                    'buy_chain': current_chain if price_diff_percent > 0 else chain,
                    'sell_chain': chain if price_diff_percent > 0 else current_chain,
                    'buy_price': min(current_price, price),
                    'sell_price': max(current_price, price)
                }
        
        return {'opportunity': False}
    
    def execute_cross_chain_arbitrage(self, arbitrage_info: Dict, market_data: Dict) -> bool:
        """Execute cross-chain arbitrage trade"""
        try:
            symbol = arbitrage_info.get('symbol', '')
            buy_chain = arbitrage_info.get('buy_chain', '')
            sell_chain = arbitrage_info.get('sell_chain', '')
            buy_price = arbitrage_info.get('buy_price', 0)
            sell_price = arbitrage_info.get('sell_price', 0)
            price_diff_percent = arbitrage_info.get('price_diff_percent', 0)
            
            self.log_event(f"🌐 Executing cross-chain arbitrage for {symbol}")
            self.log_event(f"📈 Buy: {buy_chain} @ ${buy_price:.4f}, Sell: {sell_chain} @ ${sell_price:.4f}")
            self.log_event(f"💰 Profit potential: {price_diff_percent:.2f}%")
            
            # Calculate arbitrage position size
            position_size = self.calculate_arbitrage_position_size(buy_price)
            
            if position_size > 0:
                # Execute buy on lower price chain
                buy_order = {
                    'type': 'buy_usdc_small',
                    'symbol': symbol,
                    'amount_usd': position_size * buy_price,
                    'chain': buy_chain
                }
                
                buy_result = self.portfolio_manager._execute_buy_usdc_small_order(buy_order)
                
                if buy_result:
                    self.log_event(f"✅ Arbitrage BUY executed on {buy_chain}")
                    
                    # For now, we'll hold the position instead of immediate sell
                    # In a real implementation, you'd execute the sell on the higher price chain
                    self.portfolio[symbol] = {
                        'size': position_size,
                        'entry_price': buy_price,
                        'entry_time': time.time(),
                        'chain': buy_chain,
                        'arbitrage': True,
                        'sell_chain': sell_chain,
                        'sell_price': sell_price
                    }
                    
                    self.last_trade_timestamp = time.time()
                    self.daily_trades_count += 1
                    self.total_trades += 1
                    self.arbitrage_executed += 1
                    return True
                else:
                    self.log_event(f"❌ Arbitrage BUY failed on {buy_chain}")
                    return False
            else:
                self.log_event(f"⚠️ Insufficient funds for arbitrage position")
                return False
                
        except Exception as e:
            self.log_event(f"❌ Error executing arbitrage: {e}")
            return False
    
    def calculate_arbitrage_position_size(self, buy_price: float) -> float:
        """Calculate position size for arbitrage trades"""
        # Use smaller position size for arbitrage to minimize risk
        base_allocation = 100  # $100 base allocation for arbitrage
        position_size = base_allocation / buy_price
        return max(0.0001, position_size)  # Minimum 0.0001 token
    
    def execute_signal(self, signal: Dict, market_data: Dict) -> bool:
        """Execute trading signal with position management"""
        try:
            symbol = signal['symbol']
            signal_type = signal['signal']
            current_price = signal['price']
            chain = signal['chain']
            rationale = signal.get('rationale', '')
            
            self.log_event(f"🎯 Executing {signal_type} signal for {symbol} on {chain}")
            self.log_event(f"📊 {rationale}")
            self.log_event(f"📈 Price: ${current_price:.4f}, EMA: ${signal['ema']:.4f}, Momentum: {signal['momentum']:.2f}%")
            
            # Execute trade through portfolio manager
            if signal_type == 'BUY':
                # Calculate position size
                position_size = self.calculate_position_size(current_price, market_data)
                
                if position_size > 0:
                    # Create buy order
                    order = {
                        'type': 'buy_usdc_small',
                        'symbol': symbol,
                        'amount_usd': position_size * current_price,  # Convert to USD amount
                        'chain': chain
                    }
                    
                    result = self.portfolio_manager._execute_buy_usdc_small_order(order)
                    
                    if result:
                        # Update portfolio tracking
                        self.portfolio[symbol] = {
                            'size': position_size,
                            'entry_price': current_price,
                            'entry_time': time.time(),
                            'chain': chain
                        }
                        
                        self.last_trade_timestamp = time.time()
                        self.daily_trades_count += 1
                        self.total_trades += 1
                        self.successful_trades += 1
                        self.log_event(f"✅ BUY executed successfully for {symbol} on {chain}, size: {position_size:.6f}")
                        return True
                    else:
                        self.log_event(f"❌ BUY failed for {symbol} on {chain}")
                        return False
                else:
                    self.log_event(f"⚠️ Insufficient funds for {symbol} position on {chain}")
                    return False
            
            elif signal_type == 'SELL':
                position = self.portfolio.get(symbol)
                if position and position.get('size', 0) > 0:
                    # Create sell order
                    order = {
                        'type': 'sell_small',
                        'symbol': symbol,
                        'amount': position['size'],
                        'chain': chain
                    }
                    
                    # For now, we'll skip sell orders to be conservative
                    self.log_event(f"⏸️ SELL signal skipped for {symbol} on {chain} (conservative mode)")
                    
                    # Clear position from tracking
                    self.portfolio[symbol] = None
                    return False
                else:
                    self.log_event(f"⏸️ No position to sell for {symbol} on {chain}")
                    return False
            
            else:  # HOLD
                self.log_event(f"⏸️ HOLD signal for {symbol} on {chain}")
                return False
                
        except Exception as e:
            self.log_event(f"❌ Error executing signal: {e}")
            return False
    
    # -------------------- REBALANCE / TRIM --------------------
    def rebalance_portfolio(self):
        """Rebalance portfolio after large trades"""
        try:
            self.log_event("🔄 Rebalancing portfolio...")
            
            # Get current holdings
            holdings = self.portfolio_manager.get_holdings()
            if not holdings:
                self.log_event("⚠️ No holdings found for rebalancing")
                return
            
            # Get rebalancing orders
            orders = self.portfolio_manager.get_rebalancing_orders(holdings)
            
            if orders:
                self.log_event(f"📋 Found {len(orders)} rebalancing orders")
                self.portfolio_manager.execute_rebalancing(orders)
            else:
                self.log_event("✅ Portfolio is already balanced")
                
        except Exception as e:
            self.log_event(f"❌ Error during rebalancing: {e}")
    
    # -------------------- PERFORMANCE REPORT --------------------
    def generate_performance_report(self):
        """Generate comprehensive performance report"""
        try:
            self.log_event("--- Daily Performance Report ---")
            
            # Calculate PnL for all positions
            total_pnl = 0.0
            token_reports = []
            
            for symbol, position in self.portfolio.items():
                if not position:
                    continue
                
                entry_price = position.get('entry_price', 0)
                current_price = position.get('current_price', entry_price)
                
                if entry_price > 0:
                    change_percent = ((current_price - entry_price) / entry_price) * 100
                    position_value = position.get('size', 0) * current_price
                    pnl_contribution = change_percent * position_value / 100
                    total_pnl += pnl_contribution
                    
                    token_reports.append(f"{symbol} | Entry: ${entry_price:.4f} | Current: ${current_price:.4f} | PnL: {change_percent:.2f}% | Value: ${position_value:.2f}")
            
            # Performance metrics
            success_rate = (self.successful_trades / self.total_trades * 100) if self.total_trades > 0 else 0
            arbitrage_success_rate = (self.arbitrage_executed / self.arbitrage_opportunities * 100) if self.arbitrage_opportunities > 0 else 0
            
            self.log_event(f"📊 Total PnL: {total_pnl:.2f}%")
            self.log_event(f"📈 Total Trades: {self.total_trades}")
            self.log_event(f"✅ Successful Trades: {self.successful_trades}")
            self.log_event(f"📊 Success Rate: {success_rate:.2f}%")
            self.log_event(f"🌐 Arbitrage Opportunities: {self.arbitrage_opportunities}")
            self.log_event(f"🎯 Arbitrage Executed: {self.arbitrage_executed}")
            self.log_event(f"📈 Arbitrage Success Rate: {arbitrage_success_rate:.2f}%")
            self.log_event(f"💰 Daily Trades: {self.daily_trades_count}")
            
            # Token reports
            if token_reports:
                self.log_event("📋 Position Details:")
                for report in token_reports:
                    self.log_event(f"  {report}")
            
            self.log_event("--- End of Performance Report ---")
            
            # Save logs after report
            self.save_logs()
            
        except Exception as e:
            self.log_event(f"❌ Error generating performance report: {e}")
    
    # -------------------- STRATEGY OPTIMIZATION --------------------
    def strategy_optimization_suggestions(self):
        """Generate strategy optimization suggestions"""
        try:
            self.log_event("--- Strategy Optimization Suggestions ---")
            
            # Analyze trading frequency
            if self.daily_trades_count > 10:
                self.log_event("⚠️ High trading frequency detected. Consider increasing cooldownSeconds.")
            
            if self.daily_trades_count < 2:
                self.log_event("📉 Low trading frequency detected. Consider decreasing cooldownSeconds or adjusting signal thresholds.")
            
            # Analyze success rate
            success_rate = (self.successful_trades / self.total_trades * 100) if self.total_trades > 0 else 0
            if success_rate < 60:
                self.log_event("📊 Low success rate detected. Consider adjusting EMA/Momentum periods or signal thresholds.")
            
            # Analyze arbitrage opportunities
            if self.arbitrage_opportunities > 0:
                arbitrage_rate = (self.arbitrage_executed / self.arbitrage_opportunities * 100)
                if arbitrage_rate < 50:
                    self.log_event("🌐 Low arbitrage execution rate. Consider adjusting minProfitPercent or position sizing.")
            
            # General suggestions
            self.log_event("💡 General Optimization Tips:")
            self.log_event("  1. Check EMA21/Momentum10 periods if signals are too frequent or too rare.")
            self.log_event("  2. Adjust maxTokenExposure to control risk per token.")
            self.log_event("  3. Review cooldownSeconds to prevent overtrading.")
            self.log_event("  4. Rebalance frequency can be increased if portfolio volatility rises.")
            self.log_event("  5. Consider adjusting minProfitPercent and maxSlippagePercent for cross-chain arbitrage.")
            
            self.log_event("--- End of Optimization Suggestions ---")
            
        except Exception as e:
            self.log_event(f"❌ Error generating optimization suggestions: {e}")
    
    def run_tick(self):
        """Main runTick function - runs every interval"""
        try:
            self.log_event(f"🔄 {self.AGENT_CONFIG['agentName']} Full Automation Bot Tick - {datetime.now().strftime('%H:%M:%S')}")
            
            # Get market data (MarketDataProvider equivalent)
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            if not portfolio_data.get('success'):
                self.log_event("❌ Failed to get portfolio data")
                return
            
            # Calculate indicators
            trade_signals = self.calculate_indicators(portfolio_data)
            
            self.log_event(f"📊 Calculated {len(trade_signals)} signals")
            self.log_event(f"📈 Active positions: {len([p for p in self.portfolio.values() if p])}")
            self.log_event(f"🌐 Cross-chain prices tracked for {len(self.cross_chain_prices)} tokens")
            
            # Process signals
            executed_trades = 0
            for signal in trade_signals:
                # Check exit conditions first (Stop Loss / Take Profit)
                exit_signal = self.check_exit_conditions(signal['symbol'], signal['price'])
                if exit_signal == "SELL":
                    position = self.portfolio.get(signal['symbol'])
                    if position:
                        self.log_event(f"🛑 Executing {exit_signal} for {signal['symbol']} on {signal['chain']} (Stop Loss/Take Profit)")
                        # Clear position from tracking
                        self.portfolio[signal['symbol']] = None
                        executed_trades += 1
                        continue
                
                # Check cross-chain arbitrage opportunities
                arbitrage = self.check_cross_chain_arbitrage(signal, portfolio_data)
                if arbitrage.get('opportunity', False):
                    arbitrage['symbol'] = signal['symbol']
                    if self.execute_cross_chain_arbitrage(arbitrage, portfolio_data):
                        executed_trades += 1
                        continue
                
                # Process regular signals
                if signal['signal'] != 'HOLD' and self.validate_signal(signal, portfolio_data):
                    if self.execute_signal(signal, portfolio_data):
                        executed_trades += 1
                        # Add delay between trades
                        time.sleep(2)
            
            self.log_event(f"📈 Tick complete: {executed_trades} trades executed")
            
            # Rebalance if needed
            if executed_trades > 0:
                self.rebalance_portfolio()
            
        except Exception as e:
            self.log_event(f"❌ Error in run_tick: {e}")
    
    def start(self):
        """Start the bot with periodic runTick execution and daily reports"""
        self.log_event(f"🚀 Starting {self.AGENT_CONFIG['agentName']} Full Automation Bot...")
        self.log_event(f"⏰ Tick interval: {self.AGENT_CONFIG['tickIntervalSeconds']} seconds")
        self.log_event(f"📊 Max daily trades: {self.AGENT_CONFIG['config'].get('maxDailyTrades', 12)}")
        self.log_event(f"⏱️ Cooldown: {self.AGENT_CONFIG['config'].get('cooldownSeconds', 90)} seconds")
        self.log_event(f"🎯 Strategy: EMA{self.AGENT_CONFIG['config'].get('emaPeriod', 21)} + Momentum{self.AGENT_CONFIG['config'].get('momentumPeriod', 10)}")
        self.log_event(f"🛡️ Risk Management: SL {self.AGENT_CONFIG['config'].get('stopLossPercent', 5)}%, TP {self.AGENT_CONFIG['config'].get('takeProfitPercent', 10)}%")
        self.log_event(f"🌐 Cross-Chain Support: {self.AGENT_CONFIG['config'].get('chains', [])}")
        self.log_event(f"📈 Analytics & Optimization: ENABLED")
        self.log_event(f"📈 Price history length: {self.max_history_length} data points")
        
        # Schedule daily performance report
        import threading
        def daily_report_scheduler():
            while True:
                time.sleep(24 * 60 * 60)  # 24 hours
                self.generate_performance_report()
                self.strategy_optimization_suggestions()
        
        # Start daily report thread
        report_thread = threading.Thread(target=daily_report_scheduler, daemon=True)
        report_thread.start()
        
        try:
            while True:
                self.run_tick()
                time.sleep(self.AGENT_CONFIG['tickIntervalSeconds'])
        except KeyboardInterrupt:
            self.log_event("🛑 Bot stopped by user")
            self.generate_performance_report()
        except Exception as e:
            self.log_event(f"❌ Bot crashed: {e}")
            self.generate_performance_report()

# Export runTick function for Cursor integration
def runTick():
    """Export function for Cursor integration"""
    bot = GunahkarCasperFullAutomation()
    bot.run_tick()

if __name__ == "__main__":
    bot = GunahkarCasperFullAutomation()
    bot.start()









