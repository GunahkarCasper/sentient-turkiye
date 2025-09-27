#!/usr/bin/env python3
"""
ULTRA AGGRESSIVE STRATEGY - Fixed version with working USDC cross-chain trades
"""

import requests
import json
import time
import random
from env_config import RECALL_API_KEY

class UltraAggressiveStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Strategy settings
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = 29761  # Initialize first
        self.cycle_interval = 10  # 10 seconds - ultra aggressive
        self.max_trades_per_cycle = 3
        
        # Ultra aggressive settings
        self.min_trade_amount = 0.000001  # Minimum allowed
        self.max_trades_per_cycle = 3     # Maximum trades per cycle
        self.cycle_interval = 10          # 10 seconds between cycles
        
        # Working USDC cross-chain trade pairs (WETH trades removed)
        self.trade_pairs = [
            {
                "name": "USDC_SVM_to_USDC_Arbitrum",
                "from_token": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "to_token": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                "amount": "1.0",
                "from_chain": "svm",
                "to_chain": "evm",
                "from_specific_chain": "mainnet",
                "to_specific_chain": "arbitrum"
            },
            {
                "name": "USDC_SVM_to_USDC_Optimism",
                "from_token": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "to_token": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",
                "amount": "1.0",
                "from_chain": "svm",
                "to_chain": "evm",
                "from_specific_chain": "mainnet",
                "to_specific_chain": "optimism"
            },
            {
                "name": "USDC_SVM_to_USDbC_Base",
                "from_token": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                "to_token": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
                "amount": "1.0",
                "from_chain": "svm",
                "to_chain": "evm",
                "from_specific_chain": "mainnet",
                "to_specific_chain": "base"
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
    
    def execute_trade(self, trade_pair):
        """Execute a trade using the given trade pair"""
        try:
            print(f"🔥 Executing: {trade_pair['name']}")
            
            # First get quote
            quote_params = {
                "fromToken": trade_pair["from_token"],
                "toToken": trade_pair["to_token"],
                "amount": trade_pair["amount"],
                "fromChain": trade_pair["from_chain"],
                "fromSpecificChain": trade_pair["from_specific_chain"],
                "toChain": trade_pair["to_chain"],
                "toSpecificChain": trade_pair["to_specific_chain"]
            }
            
            quote_response = requests.get(f"{self.api_url}/api/trade/quote", 
                                        headers={"Authorization": f"Bearer {self.api_key}"},
                                        params=quote_params)
            
            if quote_response.status_code == 200:
                quote_data = quote_response.json()
                if quote_data.get("toAmount", 0) > 0:
                    # Execute trade
                    trade_data = {
                        "fromToken": trade_pair["from_token"],
                        "toToken": trade_pair["to_token"],
                        "amount": trade_pair["amount"],
                        "reason": f"Ultra aggressive: {trade_pair['name']}",
                        "fromChain": trade_pair["from_chain"],
                        "fromSpecificChain": trade_pair["from_specific_chain"],
                        "toChain": trade_pair["to_chain"],
                        "toSpecificChain": trade_pair["to_specific_chain"]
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
                            print(f"✅ Trade successful: {trade_pair['name']}")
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
        print("🔥 ULTRA AGGRESSIVE STRATEGY - STATUS")
        print("=" * 60)
        print(f"💰 Current Value: ${self.current_value:,.2f}")
        print(f"🎯 Target Value: ${self.target_value:,.2f}")
        print(f"📏 Distance to Target: ${self.target_value - self.current_value:,.2f}")
        print(f"✅ Successful Trades: {self.successful_trades}")
        print(f"❌ Failed Trades: {self.failed_trades}")
        print(f"🔄 Total Trades: {self.total_trades}")
        print(f"📈 Progress: {progress:.1f}%")
        print("=" * 60)
    
    def run_strategy(self):
        """Run the ultra aggressive strategy"""
        print("🔥 ULTRA AGGRESSIVE STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        print("🚀 Starting ULTRA AGGRESSIVE STRATEGY...")
        print("🎯 Goal: Maximum trading with working USDC cross-chain trades")
        print("⚠️  WETH trades disabled due to negative toAmount issues")
        
        cycle = 1
        
        while True:
            print(f"\n🔥 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)
            
            self.print_status()
            
            # Execute trades
            trades_executed = 0
            for trade_pair in self.trade_pairs:
                if trades_executed >= self.max_trades_per_cycle:
                    break
                    
                if self.execute_trade(trade_pair):
                    trades_executed += 1
                    time.sleep(1)  # Short delay between trades
            
            if trades_executed == 0:
                print("⏸️ No trades executed this cycle")
            else:
                print(f"✅ {trades_executed} trades executed this cycle")
            
            print(f"⏳ Waiting {self.cycle_interval} seconds before next cycle...")
            time.sleep(self.cycle_interval)
            cycle += 1

if __name__ == "__main__":
    strategy = UltraAggressiveStrategy()
    strategy.run_strategy()
