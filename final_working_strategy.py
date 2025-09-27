#!/usr/bin/env python3
"""
FINAL WORKING STRATEGY - Doğru API endpoint ve parametrelerle
"""

import time
import requests
import logging
from env_config import RECALL_API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinalWorkingStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Trading limits
        self.max_trades_per_hour = 5
        self.trade_count = 0
        self.last_reset_time = time.time()
        
        # Success tracking
        self.successful_trades = 0
        self.failed_trades = 0
        
        # Target values
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = self.get_portfolio_status()
        
        print("🚀 FINAL WORKING STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        
    def get_portfolio_status(self):
        """Get current portfolio status"""
        try:
            response = requests.get(f"{self.api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {self.api_key}"})
            if response.status_code == 200:
                data = response.json()
                total_value = 0
                
                for balance in data.get("balances", []):
                    value = balance.get("value", 0)
                    total_value += value
                    
                self.current_value = total_value
                return total_value
            else:
                return self.current_value
                
        except Exception as e:
            logger.error(f"Portfolio status error: {e}")
            return self.current_value
    
    def get_real_balances(self):
        """Get real balances from API"""
        try:
            response = requests.get(f"{self.api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {self.api_key}"})
            if response.status_code == 200:
                data = response.json()
                balances = data.get("balances", [])
                
                real_balances = {}
                for balance in balances:
                    symbol = balance.get("symbol", "UNKNOWN")
                    amount = balance.get("amount", 0)
                    chain = balance.get("specificChain", "unknown")
                    value = balance.get("value", 0)
                    
                    if amount > 0:
                        key = f"{symbol}_{chain}"
                        real_balances[key] = amount
                        
                return real_balances
                
        except Exception as e:
            logger.error(f"Error getting real balances: {e}")
            return {}
    
    def execute_trade(self, from_token, to_token, amount, reason="Final strategy"):
        """Execute trade with correct API endpoint"""
        try:
            api_url = f"{self.api_url}/api/trade/execute"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            trade_data = {
                "fromToken": from_token,
                "toToken": to_token,
                "amount": str(amount),
                "reason": reason,
                "fromChain": "evm",
                "toChain": "evm",
                "fromSpecificChain": "eth",
                "toSpecificChain": "arbitrum"
            }
            
            print(f"🔄 Executing trade: {reason}")
            print(f"  From: {from_token}")
            print(f"  To: {to_token}")
            print(f"  Amount: {amount}")
            
            response = requests.post(api_url, headers=headers, json=trade_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(f"✅ Trade successful!")
                    self.successful_trades += 1
                    self.trade_count += 1
                    return True
                else:
                    error = data.get('error', 'Unknown error')
                    print(f"❌ Trade failed: {error}")
                    self.failed_trades += 1
                    return False
            else:
                print(f"❌ HTTP Error {response.status_code}: {response.text}")
                self.failed_trades += 1
                return False
                
        except Exception as e:
            logger.error(f"Trade execution error: {e}")
            self.failed_trades += 1
            return False
    
    def try_different_trades(self):
        """Farklı trade kombinasyonlarını dene"""
        print("🔄 Trying different trade combinations...")
        
        # Test case 1: WETH_eth -> USDC_arbitrum (başarılı pattern)
        if self.execute_trade(
            from_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH_eth
            to_token="0xaf88d065e77c8cc2239327c5edb3a432268e5831",    # USDC_arbitrum
            amount="1000000000000000",  # 0.001 WETH
            reason="WETH to USDC test 1"
        ):
            return True
        
        # Test case 2: WETH_polygon -> USDC_optimism
        if self.execute_trade(
            from_token="0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",  # WETH_polygon
            to_token="0x7f5c764cbc14f9669b88837ca1490cca17c31607",    # USDC_optimism
            amount="1000000000000000",  # 0.001 WETH
            reason="WETH to USDC test 2"
        ):
            return True
        
        # Test case 3: USDC_arbitrum -> USDbC_base
        if self.execute_trade(
            from_token="0xaf88d065e77c8cc2239327c5edb3a432268e5831",  # USDC_arbitrum
            to_token="0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",    # USDbC_base
            amount="1000000",  # 1 USDC
            reason="USDC to USDbC test"
        ):
            return True
        
        return False
    
    def reset_trade_count_if_needed(self):
        """Reset trade count every hour"""
        current_time = time.time()
        if current_time - self.last_reset_time >= 3600:  # 1 hour
            self.trade_count = 0
            self.last_reset_time = current_time
            print("🔄 Trade count reset")
    
    def can_make_trade(self):
        """Check if we can make more trades"""
        self.reset_trade_count_if_needed()
        return self.trade_count < self.max_trades_per_hour
    
    def print_status(self):
        """Print current status"""
        current_value = self.get_portfolio_status()
        distance = self.target_value - current_value
        
        print("=" * 60)
        print("🚀 FINAL WORKING STRATEGY - STATUS")
        print("=" * 60)
        print(f"💰 Current Value: ${current_value:,.2f}")
        print(f"🎯 Target Value: ${self.target_value:,.2f}")
        print(f"📏 Distance to Target: ${distance:,.2f}")
        print(f"⏱️ Trades This Hour: {self.trade_count}/{self.max_trades_per_hour}")
        print(f"✅ Successful Trades: {self.successful_trades}")
        print(f"❌ Failed Trades: {self.failed_trades}")
        if current_value > self.initial_value:
            progress = ((current_value - self.initial_value) / (self.target_value - self.initial_value) * 100)
            print(f"📈 Progress: {progress:.1f}%")
        else:
            print(f"📈 Progress: 0.0%")
        print("=" * 60)
    
    def run_strategy(self):
        """Main strategy loop"""
        print("🚀 Starting FINAL WORKING STRATEGY...")
        print("🎯 Goal: Find working trade combination")
        print("=" * 60)
        
        cycle = 1
        
        while True:
            try:
                print(f"\n🔄 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print("=" * 60)
                
                # Print status
                self.print_status()
                
                # Try different trades if possible
                if self.can_make_trade():
                    if self.try_different_trades():
                        print("🎉 Trade executed successfully!")
                    else:
                        print("⏸️ No successful trades this cycle")
                else:
                    print("⏸️ Trade limit reached for this hour")
                
                # Check if we reached target
                current_value = self.get_portfolio_status()
                if current_value >= self.target_value:
                    print("🎉 TARGET REACHED! We're in 1st place!")
                    print("🏆 Maintaining position...")
                
                # Wait before next cycle
                wait_time = 30 if self.successful_trades > 0 else 60
                print(f"⏳ Waiting {wait_time} seconds before next cycle...")
                time.sleep(wait_time)
                
                cycle += 1
                
            except KeyboardInterrupt:
                print("\n🛑 Strategy stopped by user")
                break
            except Exception as e:
                logger.error(f"Strategy error: {e}")
                print(f"❌ Error: {e}")
                time.sleep(30)

if __name__ == "__main__":
    strategy = FinalWorkingStrategy()
    strategy.run_strategy()

















