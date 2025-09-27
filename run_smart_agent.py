#!/usr/bin/env python3
"""
Run Smart Trading Agent
1. Ajanı geçecek akıllı stratejiyi çalıştırır
"""

import sys
import os
import time
from datetime import datetime

def main():
    """Main function to run the smart agent"""
    
    print("🧠 Starting Smart Trading Agent...")
    print("🎯 Target: Beat 1st Place (A - Apes Trading Bot)")
    print("=" * 60)
    
    # Check if smart agent file exists
    if not os.path.exists('smart_trading_agent.py'):
        print("❌ Error: smart_trading_agent.py not found!")
        print("Please make sure the smart agent file exists.")
        return
    
    try:
        # Import and run the smart agent
        from smart_trading_agent import main as run_smart_agent
        
        print("✅ Smart agent loaded successfully")
        print("🧠 Starting with intelligent strategy:")
        print("   • Hybrid Strategy (Momentum + Mean Reversion)")
        print("   • Multi-Timeframe Analysis")
        print("   • Cross-Chain Arbitrage")
        print("   • Dynamic Risk Management")
        print("   • Market Sentiment Analysis")
        print("=" * 60)
        
        # Run the smart agent
        run_smart_agent()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Please check if all required dependencies are installed.")
    except Exception as e:
        print(f"❌ Error running smart agent: {e}")
        print("Falling back to improved agent...")
        
        try:
            from final_trading_agent_improved import main as run_improved_agent
            run_improved_agent()
        except Exception as e2:
            print(f"❌ Error running improved agent: {e2}")

if __name__ == "__main__":
    main()
















