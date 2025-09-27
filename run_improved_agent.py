#!/usr/bin/env python3
"""
Run Improved Trading Agent
Bu script iyileştirilmiş trading agent'ı çalıştırır
"""

import sys
import os
import time
from datetime import datetime

def main():
    """Main function to run the improved agent"""
    
    print("🚀 Starting Improved Trading Agent...")
    print("=" * 60)
    
    # Check if improved agent file exists
    if not os.path.exists('final_trading_agent_improved.py'):
        print("❌ Error: final_trading_agent_improved.py not found!")
        print("Please make sure the improved agent file exists.")
        return
    
    try:
        # Import and run the improved agent
        from final_trading_agent_improved import main as run_agent
        
        print("✅ Improved agent loaded successfully")
        print("🎯 Starting with optimized settings:")
        print("   • Max Daily Trades: 50 (was 223)")
        print("   • Stop-Loss: 5%")
        print("   • Take-Profit: 8%")
        print("   • Max Concurrent Positions: 2")
        print("   • Volatility Filtering: Enabled")
        print("   • Risk Management: Enhanced")
        print("=" * 60)
        
        # Run the agent
        run_agent()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Please check if all required dependencies are installed.")
    except Exception as e:
        print(f"❌ Error running improved agent: {e}")
        print("Falling back to original agent...")
        
        try:
            from final_trading_agent import main as run_original_agent
            run_original_agent()
        except Exception as e2:
            print(f"❌ Error running original agent: {e2}")

if __name__ == "__main__":
    main()
















