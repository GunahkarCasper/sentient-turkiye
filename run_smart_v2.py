#!/usr/bin/env python3
"""
Run Smart Trading Agent V2
Gerçek bakiyelere uygun akıllı trading agent'ı çalıştırır
"""

import sys
import os
import time
from datetime import datetime

def main():
    """Main function to run the smart V2 agent"""
    
    print("🧠 Starting Smart Trading Agent V2...")
    print("💰 Based on Real Balances: $28,660.08")
    print("🎯 Target: Beat 1st Place with Conservative Strategy")
    print("=" * 60)
    
    # Check if smart V2 agent file exists
    if not os.path.exists('smart_trading_agent_v2.py'):
        print("❌ Error: smart_trading_agent_v2.py not found!")
        print("Please make sure the smart V2 agent file exists.")
        return
    
    try:
        # Import and run the smart V2 agent
        from smart_trading_agent_v2 import main as run_smart_v2_agent
        
        print("✅ Smart V2 agent loaded successfully")
        print("🧠 Starting with real balance strategy:")
        print("   • Portfolio Value: $28,660.08")
        print("   • Conservative Hybrid Strategy")
        print("   • Real Balance Integration")
        print("   • Safe Trade Sizing (2-5% of portfolio)")
        print("   • Multi-Chain Trading")
        print("=" * 60)
        
        # Run the smart V2 agent
        run_smart_v2_agent()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Please check if all required dependencies are installed.")
    except Exception as e:
        print(f"❌ Error running smart V2 agent: {e}")
        print("Falling back to original smart agent...")
        
        try:
            from smart_trading_agent import main as run_smart_agent
            run_smart_agent()
        except Exception as e2:
            print(f"❌ Error running original smart agent: {e2}")

if __name__ == "__main__":
    main()
















