#!/usr/bin/env python3
"""
Network Tester - Test all networks to find working ones
"""

import time
import logging
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NetworkTester:
    """Test all networks for trading"""
    
    def __init__(self):
        self.client = RecallClient()
        
        # All networks to test
        self.networks = [
            {"name": "Ethereum", "chain": "eth", "token": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"},
            {"name": "Polygon", "chain": "polygon", "token": "USDC", "address": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"},
            {"name": "Base", "chain": "base", "token": "USDbC", "address": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA"},
            {"name": "Arbitrum", "chain": "arbitrum", "token": "USDC", "address": "0xaf88d065e77c8cc2239327c5edb3a432268e5831"},
            {"name": "Optimism", "chain": "optimism", "token": "USDC", "address": "0x7f5c764cbc14f9669b88837ca1490cca17c31607"},
            {"name": "Solana", "chain": "svm", "token": "USDC", "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"}
        ]
        
        # Target tokens to buy
        self.target_tokens = [
            {"name": "WETH", "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"},
            {"name": "WBTC", "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599"},
            {"name": "SOL", "address": "So11111111111111111111111111111111111111112"}
        ]
    
    def test_network_balance(self, network):
        """Test if we can get balance from a network"""
        try:
            print(f"🔍 Testing {network['name']} balance...")
            
            portfolio = self.client.get_portfolio()
            balances = portfolio.get('balances', [])
            
            for balance in balances:
                if (balance.get('specificChain') == network['chain'] and 
                    balance.get('tokenAddress') == network['address']):
                    amount = balance.get('amount', 0)
                    value = balance.get('value', 0)
                    print(f"  ✅ {network['name']}: {amount} {network['token']} (${value:.2f})")
                    return True
            
            print(f"  ❌ {network['name']}: No balance found")
            return False
            
        except Exception as e:
            print(f"  ❌ {network['name']}: Error - {e}")
            return False
    
    def test_network_trade(self, network, target_token, amount_usdc):
        """Test trading on a specific network"""
        try:
            print(f"🔄 Testing {amount_usdc} USDC -> {target_token['name']} on {network['name']}...")
            
            result = self.client.execute_trade(
                from_token=network['address'],
                to_token=target_token['address'],
                amount=str(int(amount_usdc * 1e6)),  # Convert to base units
                reason=f"Network test: {network['name']} -> {target_token['name']}",
                from_specific_chain=network['chain'],
                to_specific_chain=network['chain']
            )
            
            if result.get('success'):
                print(f"  ✅ SUCCESS! {network['name']} trade worked!")
                return True
            else:
                error = result.get('error', 'Unknown error')
                print(f"  ❌ FAILED: {error}")
                return False
                
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            return False
    
    def test_all_networks(self):
        """Test all networks systematically"""
        print("🚀 Testing All Networks...")
        print("=" * 60)
        
        working_networks = []
        
        # Step 1: Check balances on all networks
        print("\n📊 Step 1: Checking balances...")
        for network in self.networks:
            if self.test_network_balance(network):
                working_networks.append(network)
        
        if not working_networks:
            print("❌ No networks with balances found!")
            return []
        
        print(f"\n✅ Found {len(working_networks)} networks with balances")
        
        # Step 2: Test small trades on each network
        print("\n🧪 Step 2: Testing small trades...")
        test_amounts = [0.1, 0.5, 1, 5, 10]
        
        for network in working_networks:
            print(f"\n🔗 Testing {network['name']}...")
            
            for amount in test_amounts:
                for target in self.target_tokens:
                    if self.test_network_trade(network, target, amount):
                        print(f"🎉 {network['name']} is WORKING with {amount} USDC!")
                        return [network]
                    
                    time.sleep(1)  # Rate limiting
        
        print("\n❌ No working trades found on any network")
        return []
    
    def test_price_quotes(self):
        """Test getting price quotes on all networks"""
        print("\n💰 Testing price quotes...")
        
        for network in self.networks:
            try:
                print(f"🔍 Testing {network['name']} price quote...")
                
                quote = self.client.get_trade_quote(
                    from_token=network['address'],
                    to_token=self.target_tokens[0]['address'],  # WETH
                    amount="1000000",  # 1 USDC
                    from_specific_chain=network['chain'],
                    to_specific_chain=network['chain']
                )
                
                if quote and not quote.get('error'):
                    print(f"  ✅ {network['name']}: Price quote works")
                else:
                    print(f"  ❌ {network['name']}: Price quote failed")
                    
            except Exception as e:
                print(f"  ❌ {network['name']}: Error - {e}")
            
            time.sleep(1)

def main():
    """Run network tests"""
    print("🚀 Starting Network Tester...")
    print("🎯 Goal: Find working networks for trading")
    print("=" * 60)
    
    tester = NetworkTester()
    
    # Test 1: Price quotes
    tester.test_price_quotes()
    
    # Test 2: All networks
    working_networks = tester.test_all_networks()
    
    if working_networks:
        print(f"\n🎉 SUCCESS! Found {len(working_networks)} working network(s):")
        for network in working_networks:
            print(f"  - {network['name']} ({network['chain']})")
    else:
        print("\n❌ No working networks found")
    
    print("\n🏁 Network testing completed!")

if __name__ == "__main__":
    main()

