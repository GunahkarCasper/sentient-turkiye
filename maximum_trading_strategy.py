#!/usr/bin/env python3
"""
MAXIMUM TRADING STRATEGY - Yarışma kurallarına göre maksimum trading
"""

import time
import requests
import logging
import random
from env_config import RECALL_API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MaximumTradingStrategy:
    def __init__(self):
        self.api_key = RECALL_API_KEY
        self.api_url = "https://api.competitions.recall.network"
        
        # Competition rules
        self.min_trade_amount = 0.000001
        self.max_trade_percent = 0.25  # 25% of portfolio
        self.rate_limit_trades = 100   # requests per minute
        self.rate_limit_balance = 30   # requests per minute
        
        # Trading tracking
        self.trade_count = 0
        self.successful_trades = 0
        self.failed_trades = 0
        self.last_trade_time = time.time()
        self.last_balance_check = time.time()
        
        # Target values
        self.target_value = 32000
        self.initial_value = 29761
        self.current_value = self.get_portfolio_status()
        
        # Available chains and tokens
        self.available_chains = ["eth", "polygon", "bsc", "arbitrum", "base", "optimism", "avalanche", "linea", "svm"]
        self.token_pairs = self.get_token_pairs()
        
        print("🚀 MAXIMUM TRADING STRATEGY INITIALIZED")
        print(f"🎯 Target: ${self.target_value:,.2f}")
        print(f"💰 Current: ${self.current_value:,.2f}")
        print(f"📏 Distance: ${self.target_value - self.current_value:,.2f}")
        print(f"🔗 Available Chains: {len(self.available_chains)}")
        print(f"🔄 Token Pairs: {len(self.token_pairs)}")
        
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
    
    def get_token_pairs(self):
        """Get all available token pairs for cross-chain trading"""
        pairs = []
        
        # WETH pairs (high liquidity)
        weth_tokens = {
            "eth": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
            "polygon": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619",
            "arbitrum": "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",
            "base": "0x4200000000000000000000000000000000000006",
            "optimism": "0x4200000000000000000000000000000000000006"
        }
        
        # USDC pairs (stable)
        usdc_tokens = {
            "eth": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            "polygon": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
            "arbitrum": "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
            "base": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",
            "optimism": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"
        }
        
        # Create WETH <-> USDC pairs
        for from_chain, from_token in weth_tokens.items():
            for to_chain, to_token in usdc_tokens.items():
                if from_chain != to_chain:
                    pairs.append({
                        "from_chain": from_chain,
                        "from_token": from_token,
                        "to_chain": to_chain,
                        "to_token": to_token,
                        "type": "WETH_USDC"
                    })
        
        # Add reverse pairs
        for from_chain, from_token in usdc_tokens.items():
            for to_chain, to_token in weth_tokens.items():
                if from_chain != to_chain:
                    pairs.append({
                        "from_chain": from_chain,
                        "from_token": from_token,
                        "to_chain": to_chain,
                        "to_token": to_token,
                        "type": "USDC_WETH"
                    })
        
        return pairs
    
    def calculate_trade_amount(self, balance, token_type):
        """Calculate optimal trade amount based on rules"""
        portfolio_value = self.get_portfolio_status()
        max_amount_usd = portfolio_value * self.max_trade_percent
        
        if token_type == "WETH":
            # Use 10-25% of available balance, but max 25% of portfolio
            weth_price = 4500  # Approximate
            max_weth_amount = max_amount_usd / weth_price
            trade_amount = min(balance * random.uniform(0.1, 0.25), max_weth_amount)
            return max(trade_amount, self.min_trade_amount)
        else:
            # USDC - use 5-15% of balance
            trade_amount = balance * random.uniform(0.05, 0.15)
            return max(trade_amount, self.min_trade_amount)
    
    def get_balances(self):
        """Get current balances with rate limiting"""
        current_time = time.time()
        if current_time - self.last_balance_check < 2:  # 2 seconds between checks
            time.sleep(2)
        
        try:
            response = requests.get(f"{self.api_url}/api/agent/balances", 
                                  headers={"Authorization": f"Bearer {self.api_key}"})
            if response.status_code == 200:
                data = response.json()
                balances = {}
                
                for balance in data.get("balances", []):
                    symbol = balance.get("symbol", "UNKNOWN")
                    amount = balance.get("amount", 0)
                    chain = balance.get("specificChain", "unknown")
                    token_address = balance.get("tokenAddress", "")
                    
                    if amount > 0:
                        key = f"{symbol}_{chain}"
                        balances[key] = {
                            "amount": amount,
                            "address": token_address,
                            "chain": chain,
                            "symbol": symbol
                        }
                
                self.last_balance_check = current_time
                return balances
            else:
                return {}
                
        except Exception as e:
            logger.error(f"Balance check error: {e}")
            return {}
    
    def execute_trade(self, pair, trade_amount, reason="Maximum trading"):
        """Execute trade with rate limiting"""
        current_time = time.time()
        if current_time - self.last_trade_time < 0.6:  # 0.6 seconds between trades (100/min)
            time.sleep(0.6)
        
        try:
            api_url = f"{self.api_url}/api/trade/execute"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Convert to base units
            if pair["type"] == "WETH_USDC":
                base_amount = int(trade_amount * (10 ** 18))  # WETH has 18 decimals
            else:
                base_amount = int(trade_amount * (10 ** 6))   # USDC has 6 decimals
            
            trade_data = {
                "fromToken": pair["from_token"],
                "toToken": pair["to_token"],
                "amount": str(base_amount),
                "reason": reason,
                "fromChain": "evm" if pair["from_chain"] != "svm" else "svm",
                "toChain": "evm" if pair["to_chain"] != "svm" else "svm",
                "fromSpecificChain": pair["from_chain"],
                "toSpecificChain": pair["to_chain"]
            }
            
            print(f"🔄 Executing trade: {pair['type']}")
            print(f"  From: {pair['from_chain']} -> To: {pair['to_chain']}")
            print(f"  Amount: {trade_amount:.6f}")
            
            response = requests.post(api_url, headers=headers, json=trade_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(f"✅ Trade successful!")
                    self.successful_trades += 1
                    self.trade_count += 1
                    self.last_trade_time = current_time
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
    
    def find_tradeable_pairs(self, balances):
        """Find pairs that can be traded with current balances"""
        tradeable_pairs = []
        
        for pair in self.token_pairs:
            from_key = f"{pair['type'].split('_')[0]}_{pair['from_chain']}"
            if from_key in balances:
                balance_info = balances[from_key]
                trade_amount = self.calculate_trade_amount(balance_info["amount"], balance_info["symbol"])
                
                if trade_amount >= self.min_trade_amount:
                    tradeable_pairs.append({
                        "pair": pair,
                        "amount": trade_amount,
                        "balance": balance_info["amount"]
                    })
        
        return tradeable_pairs
    
    def execute_maximum_trades(self):
        """Execute maximum number of trades based on rules"""
        print("🔄 Executing maximum trades...")
        
        # Get current balances
        balances = self.get_balances()
        if not balances:
            print("❌ No balances found")
            return False
        
        # Find tradeable pairs
        tradeable_pairs = self.find_tradeable_pairs(balances)
        if not tradeable_pairs:
            print("❌ No tradeable pairs found")
            return False
        
        # Sort by potential profit (WETH trades first)
        tradeable_pairs.sort(key=lambda x: 1 if "WETH" in x["pair"]["type"] else 2)
        
        trades_executed = 0
        max_trades_per_cycle = 5  # Conservative limit
        
        for trade_info in tradeable_pairs[:max_trades_per_cycle]:
            if self.execute_trade(trade_info["pair"], trade_info["amount"]):
                trades_executed += 1
                print(f"🎉 Trade {trades_executed} executed!")
            
            # Rate limiting
            time.sleep(0.6)
        
        return trades_executed > 0
    
    def print_status(self):
        """Print current status"""
        current_value = self.get_portfolio_status()
        distance = self.target_value - current_value
        
        print("=" * 60)
        print("🚀 MAXIMUM TRADING STRATEGY - STATUS")
        print("=" * 60)
        print(f"💰 Current Value: ${current_value:,.2f}")
        print(f"🎯 Target Value: ${self.target_value:,.2f}")
        print(f"📏 Distance to Target: ${distance:,.2f}")
        print(f"✅ Successful Trades: {self.successful_trades}")
        print(f"❌ Failed Trades: {self.failed_trades}")
        print(f"🔄 Total Trades: {self.trade_count}")
        if current_value > self.initial_value:
            progress = ((current_value - self.initial_value) / (self.target_value - self.initial_value) * 100)
            print(f"📈 Progress: {progress:.1f}%")
        else:
            print(f"📈 Progress: 0.0%")
        print("=" * 60)
    
    def run_strategy(self):
        """Main strategy loop"""
        print("🚀 Starting MAXIMUM TRADING STRATEGY...")
        print("🎯 Goal: Maximum trading within competition rules")
        print("=" * 60)
        
        cycle = 1
        
        while True:
            try:
                print(f"\n🔄 Cycle {cycle} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print("=" * 60)
                
                # Print status
                self.print_status()
                
                # Execute maximum trades
                if self.execute_maximum_trades():
                    print("🎉 Trades executed successfully!")
                else:
                    print("⏸️ No trades executed this cycle")
                
                # Check if we reached target
                current_value = self.get_portfolio_status()
                if current_value >= self.target_value:
                    print("🎉 TARGET REACHED! We're in 1st place!")
                    print("🏆 Maintaining position...")
                
                # Wait before next cycle (shorter for maximum trading)
                wait_time = 15 if self.successful_trades > 0 else 30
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
    strategy = MaximumTradingStrategy()
    strategy.run_strategy()

















