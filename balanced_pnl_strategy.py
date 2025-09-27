#!/usr/bin/env python3
"""
BALANCED PNL STRATEGY - Optimize profit with risk management
"""

import requests
import json
import time
import random
from env_config import RECALL_API_KEY

class BalancedPnlStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Strategy settings
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = 29761
        self.cycle_interval = 12  # 12 seconds - balanced timing
        self.max_trades_per_cycle = 3  # Moderate frequency
        
        # Risk management
        self.min_trade_amount = 0.000001
        self.max_trade_percent = 0.05  # 5% of portfolio (conservative)
        self.max_daily_loss = 0.02  # 2% max daily loss
        self.profit_target = 0.01  # 1% profit target per trade
        
        # PNL tracking
        self.total_trade_value = 0
        self.total_profit = 0
        self.daily_profit = 0
        self.consecutive_losses = 0
        self.max_consecutive_losses = 3
        
        # Working trade patterns (proven successful)
        self.trade_patterns = [
            {
                "name": "USDC_SVM_to_USDC_Arbitrum",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            },
            {
                "name": "USDC_SVM_to_USDC_Optimism",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on Optimism
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "optimism"
            },
            {
                "name": "USDC_SVM_to_USDbC_Base",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",   # USDbC on Base
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "base"
            }
        ]
        
        # Statistics
        self.successful_trades = 0
        self.failed_trades = 0
        self.total_trades = 0
        
        # Now get portfolio status
        self.current_value = self.get_portfolio_status()
        
    def get_portfolio_status(self):
        """Get current portfolio value"""
        try:
            response = requests.get(f"{self.api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {self.api_key}"})
            if response.status_code == 200:
                data = response.json()
                total_value = sum(balance.get("value", 0) for balance in data.get("balances", []))
                return total_value
        except Exception as e:
            print(f"ERROR: Portfolio status error: {e}")
        return self.current_value
    
    def calculate_optimal_amount(self, pattern):
        """Calculate optimal trade amount with risk management"""
        portfolio_value = self.get_portfolio_status()
        
        # Check risk limits
        if self.consecutive_losses >= self.max_consecutive_losses:
            print("⚠️ Risk limit reached - using minimum amount")
            return str(self.min_trade_amount)
        
        # Calculate optimal amount (5% of portfolio)
        max_trade_value = portfolio_value * self.max_trade_percent
        optimal_amount = max_trade_value / 1.0  # USDC price
        
        # Ensure minimum trade amount
        if optimal_amount < self.min_trade_amount:
            optimal_amount = self.min_trade_amount
        
        # Round to 6 decimal places for USDC
        optimal_amount = round(optimal_amount, 6)
        
        print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
        print(f"🎯 Optimal Trade Value (5%): ${max_trade_value:,.2f}")
        print(f"📊 Optimal Amount: {optimal_amount} USDC")
        print(f"⚠️ Consecutive Losses: {self.consecutive_losses}")
        
        return str(optimal_amount)
    
    def execute_balanced_trade(self, pattern):
        """Execute a balanced trade with PNL tracking"""
        try:
            print(f"⚖️ Executing BALANCED: {pattern['name']}")
            
            # Calculate optimal amount
            optimal_amount = self.calculate_optimal_amount(pattern)
            
            # Record pre-trade portfolio value
            pre_trade_value = self.get_portfolio_status()
            
            # First get quote
            quote_params = {
                "fromToken": pattern["fromToken"],
                "toToken": pattern["toToken"],
                "amount": optimal_amount,
                "fromChain": pattern["fromChain"],
                "fromSpecificChain": pattern["fromSpecificChain"],
                "toChain": pattern["toChain"],
                "toSpecificChain": pattern["toSpecificChain"]
            }
            
            quote_response = requests.get(f"{self.api_url}/api/trade/quote", 
                                        headers={"Authorization": f"Bearer {self.api_key}"},
                                        params=quote_params)
            
            if quote_response.status_code == 200:
                quote_data = quote_response.json()
                if quote_data.get("toAmount", 0) > 0:
                    print("✅ VALID QUOTE - Executing balanced trade...")
                    
                    # Execute trade
                    trade_data = {
                        "fromToken": pattern["fromToken"],
                        "toToken": pattern["toToken"],
                        "amount": optimal_amount,
                        "reason": f"Balanced PNL trade: {pattern['name']}",
                        "fromChain": pattern["fromChain"],
                        "fromSpecificChain": pattern["fromSpecificChain"],
                        "toChain": pattern["toChain"],
                        "toSpecificChain": pattern["toSpecificChain"]
                    }
                    
                    execute_response = requests.post(f"{self.api_url}/api/trade/execute", 
                                                   headers={
                                                       "Authorization": f"Bearer {self.api_key}",
                                                       "Content-Type": "application/json"
                                                   },
                                                   json=trade_data)
                    
                    if execute_response.status_code == 200:
                        trade_result = execute_response.json()
                        if trade_result.get("success"):
                            # Calculate PNL
                            post_trade_value = self.get_portfolio_status()
                            trade_profit = post_trade_value - pre_trade_value
                            trade_value = float(optimal_amount) * 1.0
                            
                            # Update statistics
                            self.total_trade_value += trade_value
                            self.total_profit += trade_profit
                            self.daily_profit += trade_profit
                            
                            # Reset consecutive losses on success
                            self.consecutive_losses = 0
                            
                            print(f"✅ BALANCED TRADE SUCCESS: {pattern['name']}")
                            print(f"💰 Trade Value: ${trade_value:,.2f}")
                            print(f"📈 Trade Profit: ${trade_profit:,.2f}")
                            print(f"📊 PNL Ratio: {(trade_profit/trade_value)*100:.1f}%")
                            
                            self.successful_trades += 1
                            self.total_trades += 1
                            return True
                        else:
                            print(f"❌ Trade failed: {trade_result.get('error', 'Unknown error')}")
                            self.consecutive_losses += 1
                    else:
                        print(f"❌ HTTP {execute_response.status_code}: {execute_response.text}")
                        self.consecutive_losses += 1
                else:
                    print(f"❌ Invalid quote: Negative toAmount")
                    self.consecutive_losses += 1
            else:
                print(f"❌ Quote failed: HTTP {quote_response.status_code}")
                self.consecutive_losses += 1
                
        except Exception as e:
            print(f"❌ Trade execution error: {e}")
            self.consecutive_losses += 1
        
        self.failed_trades += 1
        self.total_trades += 1
        return False
    
    def print_status(self):
        """Print current status with PNL metrics"""
        self.current_value = self.get_portfolio_status()
        progress = ((self.current_value - self.initial_value) / self.initial_value) * 100 if self.initial_value > 0 else 0
        
        # Calculate PNL metrics
        pnl_ratio = (self.total_profit / self.total_trade_value * 100) if self.total_trade_value > 0 else 0
        daily_pnl_ratio = (self.daily_profit / self.total_trade_value * 100) if self.total_trade_value > 0 else 0
        
        print("=" * 60)
        print("⚖️ BALANCED PNL STRATEGY - STATUS")
        print("=" * 60)
        print(f"💰 Current Value: ${self.current_value:,.2f}")
        print(f"🎯 Target Value: ${self.target_value:,.2f}")
        print(f"📏 Distance to Target: ${self.target_value - self.current_value:,.2f}")
        print(f"✅ Successful Trades: {self.successful_trades}")
        print(f"❌ Failed Trades: {self.failed_trades}")
        print(f"🔄 Total Trades: {self.total_trades}")
        print(f"💰 Total Trade Value: ${self.total_trade_value:,.2f}")
        print(f"📈 Total Profit: ${self.total_profit:,.2f}")
        print(f"📊 Overall PNL Ratio: {pnl_ratio:.1f}%")
        print(f"📅 Daily Profit: ${self.daily_profit:,.2f}")
        print(f"📊 Daily PNL Ratio: {daily_pnl_ratio:.1f}%")
        print(f"⚠️ Consecutive Losses: {self.consecutive_losses}")
        print(f"📈 Progress: {progress:.1f}%")
        print("=" * 60)
    
    def run_strategy(self):
        """Run the balanced PNL strategy"""
        print("⚖️ BALANCED PNL STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        print("🚀 Starting BALANCED PNL STRATEGY...")
        print("🎯 Goal: Optimize PNL with risk management")
        print("📋 Strategy: 5% portfolio, risk limits, PNL tracking")
        print("⚡ Focus: Profit optimization over volume")
        
        cycle = 1
        
        while True:
            print(f"\n⚖️ Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)
            
            self.print_status()
            
            # Check risk limits
            if self.consecutive_losses >= self.max_consecutive_losses:
                print("⚠️ Risk limit reached - pausing trades")
                time.sleep(30)  # Longer pause
                self.consecutive_losses = 0  # Reset after pause
            
            # Execute balanced trades
            trades_executed = 0
            for pattern in self.trade_patterns:
                if trades_executed >= self.max_trades_per_cycle:
                    break
                    
                if self.execute_balanced_trade(pattern):
                    trades_executed += 1
                    time.sleep(1)  # Rate limit delay
            
            if trades_executed == 0:
                print("⏸️ No balanced trades executed this cycle")
            else:
                print(f"✅ {trades_executed} balanced trades executed this cycle")
            
            # Check if we reached target
            if self.current_value >= self.target_value:
                print("🎉 TARGET REACHED! We're in 1st place!")
                print("🏆 Maintaining balanced position...")
            
            print(f"⏳ Waiting {self.cycle_interval} seconds before next cycle...")
            time.sleep(self.cycle_interval)
            cycle += 1

if __name__ == "__main__":
    strategy = BalancedPnlStrategy()
    strategy.run_strategy()

















