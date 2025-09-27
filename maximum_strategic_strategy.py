#!/usr/bin/env python3
"""
MAXIMUM STRATEGIC STRATEGY - Follow competition rules for 1st place
"""

import requests
import json
import time
import random
from env_config import RECALL_API_KEY

class MaximumStrategicStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Strategy settings
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = 29761
        self.cycle_interval = 15  # 15 seconds - strategic timing
        self.max_trades_per_cycle = 2  # Quality over quantity
        
        # Competition rules
        self.min_trade_amount = 0.000001
        self.max_trade_percent = 0.25  # 25% of portfolio value
        self.rate_limit_delay = 1  # Respect rate limits
        
        # Strategic trade patterns (25% portfolio value)
        self.strategic_patterns = [
            {
                "name": "USDC_SVM_to_USDC_Arbitrum_25%",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            },
            {
                "name": "USDC_SVM_to_USDC_Optimism_25%",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on Optimism
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "optimism"
            },
            {
                "name": "USDC_SVM_to_USDbC_Base_25%",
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
        self.total_trade_value = 0
        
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
    
    def calculate_strategic_amount(self, pattern):
        """Calculate strategic trade amount (25% of portfolio value)"""
        portfolio_value = self.get_portfolio_status()
        max_trade_value = portfolio_value * self.max_trade_percent
        
        # Get USDC price (approximately $1)
        usdc_price = 1.0
        strategic_amount = max_trade_value / usdc_price
        
        # Ensure minimum trade amount
        if strategic_amount < self.min_trade_amount:
            strategic_amount = self.min_trade_amount
        
        # Round to 6 decimal places for USDC
        strategic_amount = round(strategic_amount, 6)
        
        print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
        print(f"🎯 Max Trade Value (25%): ${max_trade_value:,.2f}")
        print(f"📊 Strategic Amount: {strategic_amount} USDC")
        
        return str(strategic_amount)
    
    def execute_strategic_trade(self, pattern):
        """Execute a strategic trade using 25% of portfolio value"""
        try:
            print(f"🎯 Executing STRATEGIC: {pattern['name']}")
            
            # Calculate strategic amount
            strategic_amount = self.calculate_strategic_amount(pattern)
            
            # First get quote
            quote_params = {
                "fromToken": pattern["fromToken"],
                "toToken": pattern["toToken"],
                "amount": strategic_amount,
                "fromChain": pattern["fromChain"],
                "fromSpecificChain": pattern["fromSpecificChain"],
                "toChain": pattern["toChain"],
                "toSpecificChain": pattern["toSpecificChain"]
            }
            
            print(f"📤 QUOTE REQUEST:")
            print(f"Amount: {strategic_amount} USDC (25% of portfolio)")
            print(f"Parameters: {json.dumps(quote_params, indent=2)}")
            
            quote_response = requests.get(f"{self.api_url}/api/trade/quote", 
                                        headers={"Authorization": f"Bearer {self.api_key}"},
                                        params=quote_params)
            
            if quote_response.status_code == 200:
                quote_data = quote_response.json()
                if quote_data.get("toAmount", 0) > 0:
                    print("✅ VALID QUOTE - Executing strategic trade...")
                    
                    # Execute trade
                    trade_data = {
                        "fromToken": pattern["fromToken"],
                        "toToken": pattern["toToken"],
                        "amount": strategic_amount,
                        "reason": f"Strategic 25% portfolio trade: {pattern['name']}",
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
                            trade_value = float(strategic_amount) * 1.0  # USDC value
                            self.total_trade_value += trade_value
                            print(f"✅ STRATEGIC TRADE SUCCESS: {pattern['name']}")
                            print(f"💰 Trade Value: ${trade_value:,.2f}")
                            self.successful_trades += 1
                            self.total_trades += 1
                            return True
                        else:
                            print(f"❌ Trade failed: {trade_result.get('error', 'Unknown error')}")
                    else:
                        print(f"❌ HTTP {execute_response.status_code}: {execute_response.text}")
                else:
                    print(f"❌ Invalid quote: Negative toAmount")
            else:
                print(f"❌ Quote failed: HTTP {quote_response.status_code}")
                
        except Exception as e:
            print(f"❌ Trade execution error: {e}")
        
        self.failed_trades += 1
        self.total_trades += 1
        return False
    
    def print_status(self):
        """Print current status"""
        self.current_value = self.get_portfolio_status()
        progress = ((self.current_value - self.initial_value) / self.initial_value) * 100 if self.initial_value > 0 else 0
        
        print("=" * 60)
        print("🎯 MAXIMUM STRATEGIC STRATEGY - STATUS")
        print("=" * 60)
        print(f"💰 Current Value: ${self.current_value:,.2f}")
        print(f"🎯 Target Value: ${self.target_value:,.2f}")
        print(f"📏 Distance to Target: ${self.target_value - self.current_value:,.2f}")
        print(f"✅ Successful Trades: {self.successful_trades}")
        print(f"❌ Failed Trades: {self.failed_trades}")
        print(f"🔄 Total Trades: {self.total_trades}")
        print(f"💰 Total Trade Value: ${self.total_trade_value:,.2f}")
        print(f"📈 Progress: {progress:.1f}%")
        print(f"📋 Max Trade (25%): ${self.current_value * self.max_trade_percent:,.2f}")
        print("=" * 60)
    
    def run_strategy(self):
        """Run the maximum strategic strategy"""
        print("🎯 MAXIMUM STRATEGIC STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        print("🚀 Starting MAXIMUM STRATEGIC STRATEGY...")
        print("🎯 Goal: 1st place with 25% portfolio trades")
        print("📋 Following competition rules strictly")
        print("⚡ Strategy: Maximum value, strategic timing")
        
        cycle = 1
        
        while True:
            print(f"\n🎯 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)
            
            self.print_status()
            
            # Execute strategic trades
            trades_executed = 0
            for pattern in self.strategic_patterns:
                if trades_executed >= self.max_trades_per_cycle:
                    break
                    
                if self.execute_strategic_trade(pattern):
                    trades_executed += 1
                    time.sleep(self.rate_limit_delay)  # Respect rate limits
            
            if trades_executed == 0:
                print("⏸️ No strategic trades executed this cycle")
            else:
                print(f"✅ {trades_executed} strategic trades executed this cycle")
            
            # Check if we reached target
            if self.current_value >= self.target_value:
                print("🎉 TARGET REACHED! We're in 1st place!")
                print("🏆 Maintaining strategic position...")
            
            print(f"⏳ Waiting {self.cycle_interval} seconds before next cycle...")
            time.sleep(self.cycle_interval)
            cycle += 1

if __name__ == "__main__":
    strategy = MaximumStrategicStrategy()
    strategy.run_strategy()

















