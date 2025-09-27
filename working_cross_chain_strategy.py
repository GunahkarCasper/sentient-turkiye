#!/usr/bin/env python3
"""
WORKING CROSS-CHAIN STRATEGY - Based on successful cross-chain USDC trade
"""

import requests
import json
import time
import random
from env_config import RECALL_API_KEY

class WorkingCrossChainStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Strategy settings
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = 29761
        self.cycle_interval = 20  # 20 seconds - more aggressive
        self.max_trades_per_cycle = 5  # More trades per cycle
        
        # Successful USDC cross-chain trade patterns (WETH trades removed)
        self.trade_patterns = [
            {
                "name": "USDC_SVM_to_USDC_Arbitrum",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",   # USDC on Arbitrum
                "amount": "1.0",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "arbitrum"
            },
            {
                "name": "USDC_SVM_to_USDC_Optimism",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on Optimism
                "amount": "1.0",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "optimism"
            },
            {
                "name": "USDC_SVM_to_USDbC_Base",
                "fromToken": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC on SVM
                "toToken": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",   # USDbC on Base
                "amount": "1.0",
                "fromChain": "svm",
                "fromSpecificChain": "mainnet",
                "toChain": "evm",
                "toSpecificChain": "base"
            },
            {
                "name": "USDC_Arbitrum_to_USDC_Optimism",
                "fromToken": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",  # USDC on Arbitrum
                "toToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",   # USDC on Optimism
                "amount": "1.0",
                "fromChain": "evm",
                "fromSpecificChain": "arbitrum",
                "toChain": "evm",
                "toSpecificChain": "optimism"
            },
            {
                "name": "USDC_Optimism_to_USDbC_Base",
                "fromToken": "0x7f5c764cbc14f9669b88837ca1490cca17c31607",  # USDC on Optimism
                "toToken": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",   # USDbC on Base
                "amount": "1.0",
                "fromChain": "evm",
                "fromSpecificChain": "optimism",
                "toChain": "evm",
                "toSpecificChain": "base"
            }
        ]
        
        # Statistics
        self.successful_trades = 0
        self.failed_trades = 0
        self.total_trades = 0
        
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
    
    def execute_trade(self, pattern):
        """Execute a trade using the given pattern"""
        try:
            print(f"🔄 Executing: {pattern['name']}")
            
            # First get quote
            quote_params = {
                "fromToken": pattern["fromToken"],
                "toToken": pattern["toToken"],
                "amount": pattern["amount"],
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
                    # Execute trade
                    trade_data = {
                        "fromToken": pattern["fromToken"],
                        "toToken": pattern["toToken"],
                        "amount": pattern["amount"],
                        "reason": f"Cross-chain strategy: {pattern['name']}",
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
                            print(f"✅ Trade successful: {pattern['name']}")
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
        print("🚀 WORKING CROSS-CHAIN STRATEGY - STATUS")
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
        """Run the cross-chain strategy"""
        print("🚀 WORKING CROSS-CHAIN STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        print("🚀 Starting WORKING CROSS-CHAIN STRATEGY...")
        print("🎯 Goal: Use successful USDC cross-chain trade pattern")
        print("⚠️  WETH trades disabled due to negative toAmount issues")
        
        cycle = 1
        
        while True:
            print(f"\n🔄 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)
            
            self.print_status()
            
            # Execute trades
            trades_executed = 0
            for pattern in self.trade_patterns:
                if trades_executed >= self.max_trades_per_cycle:
                    break
                    
                if self.execute_trade(pattern):
                    trades_executed += 1
                    time.sleep(1)  # Shorter delay between trades
            
            if trades_executed == 0:
                print("⏸️ No trades executed this cycle")
            else:
                print(f"✅ {trades_executed} trades executed this cycle")
            
            print(f"⏳ Waiting {self.cycle_interval} seconds before next cycle...")
            time.sleep(self.cycle_interval)
            cycle += 1

if __name__ == "__main__":
    strategy = WorkingCrossChainStrategy()
    strategy.run_strategy()
