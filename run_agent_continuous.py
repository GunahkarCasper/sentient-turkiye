#!/usr/bin/env python3
"""
Continuous Agent Runner for Recall Competition
Agent will run continuously and execute trades automatically
"""

import time
import logging
from portfolio_manager import PortfolioManager
from recall_client import RecallClient

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_continuous_agent():
    """Run the agent continuously for the competition"""
    print("🤖 Starting Continuous Recall Trading Agent...")
    print("🏆 Competition Mode: Automatic Trading Only")
    print("=" * 60)
    
    # Initialize portfolio manager
    manager = PortfolioManager()
    client = RecallClient()
    
    # Check competition status
    try:
        status = client.get_competition_status()
        if status.get('active'):
            print("✅ Competition is ACTIVE")
            print(f"📅 End Date: {status.get('competition', {}).get('endDate', 'Unknown')}")
        else:
            print("⚠️ Competition not active yet")
    except Exception as e:
        print(f"❌ Error checking competition status: {e}")
    
    print("\n🔄 Agent will run continuously and execute trades automatically...")
    print("⏰ Checking every 60 seconds for rebalancing opportunities")
    print("🛑 Press Ctrl+C to stop")
    print("=" * 60)
    
    cycle_count = 0
    
    try:
        while True:
            cycle_count += 1
            print(f"\n🔄 Cycle {cycle_count} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            try:
                # Get current portfolio status
                portfolio_status = manager.get_portfolio_status()
                total_value = portfolio_status.get('total_value', 0)
                holdings = portfolio_status.get('holdings', {})
                current_allocations = portfolio_status.get('current_allocations', {})
                
                print(f"💰 Portfolio Value: ${total_value:,.2f}")
                print(f"📊 Holdings: {holdings}")
                print(f"⚖️ Current Allocations: {current_allocations}")
                
                # Get raw portfolio data to see all chains
                raw_portfolio = client.get_portfolio()
                print(f"🔗 Raw Portfolio Data: {len(raw_portfolio.get('balances', []))} balances across chains")
                
                # Check if we need to diversify from USDC only
                if len(holdings) == 1 and 'USDC' in holdings:
                    print("🎯 Portfolio is USDC-only, attempting to diversify...")
                    
                    # Try to buy small amounts of other tokens using Ethereum USDC
                    target_tokens = ['WETH', 'WBTC', 'SOL']
                    usdc_amount = holdings['USDC']
                    
                    # Use only 10% of USDC for initial diversification
                    max_trade_amount = usdc_amount * 0.1
                    
                    for token in target_tokens:
                        if max_trade_amount > 50:  # Only if we have enough USDC
                            try:
                                # Try to buy $50 worth of each token
                                trade_amount = min(50, max_trade_amount)
                                print(f"🔄 Attempting to buy {token} with {trade_amount} USDC...")
                                
                                # Execute trade using Ethereum USDC
                                result = client.execute_trade(
                                    from_token=client.TOKEN_MAP['USDC'],  # Ethereum USDC
                                    to_token=client.TOKEN_MAP[token],
                                    amount=str(int(trade_amount * 1e6)),  # USDC has 6 decimals
                                    reason=f"Initial diversification: buying {token}"
                                )
                                
                                if result.get('success'):
                                    print(f"✅ Successfully bought {token}")
                                    break
                                else:
                                    error_msg = result.get('error', 'Unknown error')
                                    print(f"❌ Failed to buy {token}: {error_msg}")
                                    
                                    # If insufficient balance, try smaller amount
                                    if 'Insufficient balance' in str(error_msg):
                                        print(f"🔄 Trying smaller amount for {token}...")
                                        smaller_amount = trade_amount * 0.5
                                        if smaller_amount >= 10:  # Minimum $10
                                            result2 = client.execute_trade(
                                                from_token=client.TOKEN_MAP['USDC'],
                                                to_token=client.TOKEN_MAP[token],
                                                amount=str(int(smaller_amount * 1e6)),
                                                reason=f"Small diversification: buying {token}"
                                            )
                                            if result2.get('success'):
                                                print(f"✅ Successfully bought {token} with smaller amount")
                                                break
                                            else:
                                                print(f"❌ Still failed with smaller amount: {result2.get('error')}")
                                        
                            except Exception as e:
                                print(f"❌ Error buying {token}: {e}")
                
                # Run normal rebalancing
                print("🔄 Running portfolio rebalancing...")
                rebalance_result = manager.rebalance_portfolio()
                
                if rebalance_result:
                    print("✅ Rebalancing completed successfully")
                else:
                    print("ℹ️ No rebalancing needed or rebalancing failed")
                
                # Wait before next cycle
                print("⏳ Waiting 60 seconds before next cycle...")
                time.sleep(60)
                
            except Exception as e:
                logger.error(f"Error in cycle {cycle_count}: {e}")
                print(f"❌ Cycle {cycle_count} failed: {e}")
                print("⏳ Waiting 60 seconds before retry...")
                time.sleep(60)
                
    except KeyboardInterrupt:
        print("\n\n🛑 Agent stopped by user")
        print("👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        print("🔄 Restarting in 60 seconds...")
        time.sleep(60)
        run_continuous_agent()

if __name__ == "__main__":
    run_continuous_agent()
