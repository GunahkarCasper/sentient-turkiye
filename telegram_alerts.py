#!/usr/bin/env python3
"""
Gunahkar Casper - Telegram Alerts Module
Simple Telegram alert system for trading notifications
"""

import json
import os
from telegram import Bot
from telegram.error import TelegramError
from typing import Optional

class TelegramAlerts:
    """Simple Telegram alert system for trading notifications"""
    
    def __init__(self, config_file: str = "telegram_config.json"):
        """Initialize Telegram alerts with configuration"""
        self.config = self._load_config(config_file)
        self.bot = Bot(token=self.config.get("token"))
        self.chat_id = self.config.get("chat_id")
        
        if not self.config.get("token") or self.config.get("token") == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
            print("❌ Telegram token not configured. Alerts will be disabled.")
            self.enabled = False
        else:
            self.enabled = True
            print(f"✅ Telegram alerts enabled for chat ID: {self.chat_id}")
    
    def _load_config(self, config_file: str) -> dict:
        """Load Telegram configuration"""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        return {}
    
    async def send_message(self, message: str, parse_mode: str = "Markdown") -> bool:
        """Send a message to Telegram"""
        if not self.enabled or not self.chat_id:
            print(f"📱 Telegram alert (disabled): {message}")
            return False
        
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=parse_mode
            )
            print(f"✅ Telegram alert sent: {message[:50]}...")
            return True
        except TelegramError as e:
            print(f"❌ Telegram error: {e}")
            return False
    
    async def send_trade_alert(self, symbol: str, side: str, amount: float, price: float, success: bool = True):
        """Send trade execution alert"""
        if not self.config.get("settings", {}).get("trade_alerts", True):
            return
        
        status_emoji = "✅" if success else "❌"
        side_emoji = "🟢" if side.lower() == "buy" else "🔴"
        
        message = f"""
{status_emoji} **Trade Executed**

{side_emoji} **{side.upper()} {symbol}**
💰 Amount: {amount:.6f}
💵 Price: ${price:.4f}
📊 Status: {'Success' if success else 'Failed'}

⏰ Time: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    async def send_portfolio_alert(self, total_value: float, change_percent: float = None):
        """Send portfolio status alert"""
        if not self.config.get("settings", {}).get("portfolio_alerts", True):
            return
        
        message = f"""
📊 **Portfolio Update**

💰 Total Value: ${total_value:,.2f}
        """
        
        if change_percent is not None:
            change_emoji = "📈" if change_percent >= 0 else "📉"
            message += f"\n{change_emoji} Change: {change_percent:+.2f}%"
        
        message += f"\n\n⏰ Time: {self._get_current_time()}"
        
        await self.send_message(message.strip())
    
    async def send_competition_alert(self, rank: int, portfolio_value: float, participants: int):
        """Send competition status alert"""
        if not self.config.get("settings", {}).get("competition_alerts", True):
            return
        
        medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
        
        message = f"""
🏆 **Competition Update**

{medal} **Your Rank:** {rank}
💰 Portfolio Value: ${portfolio_value:,.2f}
👥 Total Participants: {participants}

⏰ Time: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    async def send_rebalancing_alert(self, orders_count: int, success: bool = True):
        """Send portfolio rebalancing alert"""
        status_emoji = "✅" if success else "❌"
        
        message = f"""
🔄 **Portfolio Rebalancing**

{status_emoji} **Status:** {'Completed' if success else 'Failed'}
📋 Orders Executed: {orders_count}

⏰ Time: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    async def send_error_alert(self, error_message: str, context: str = "Trading System"):
        """Send error alert"""
        message = f"""
⚠️ **Error Alert**

🔧 **Context:** {context}
❌ **Error:** {error_message}

⏰ Time: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    async def send_startup_alert(self, bot_name: str = "Gunahkar Casper"):
        """Send bot startup alert"""
        message = f"""
🚀 **{bot_name} Trading Bot Started**

✅ Bot is now running and monitoring the market
📊 Portfolio monitoring active
🔄 Auto-rebalancing enabled

⏰ Started: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    async def send_daily_report(self, total_pnl: float, trades_count: int, success_rate: float):
        """Send daily performance report"""
        pnl_emoji = "📈" if total_pnl >= 0 else "📉"
        
        message = f"""
📊 **Daily Performance Report**

{pnl_emoji} **Total PnL:** {total_pnl:+.2f}%
📈 **Trades Executed:** {trades_count}
🎯 **Success Rate:** {success_rate:.1f}%

⏰ Report Time: {self._get_current_time()}
        """
        
        await self.send_message(message.strip())
    
    def _get_current_time(self) -> str:
        """Get current time string"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

# Global instance for easy access
telegram_alerts = TelegramAlerts()

# Convenience functions
async def send_trade_alert(symbol: str, side: str, amount: float, price: float, success: bool = True):
    """Send trade alert"""
    await telegram_alerts.send_trade_alert(symbol, side, amount, price, success)

async def send_portfolio_alert(total_value: float, change_percent: float = None):
    """Send portfolio alert"""
    await telegram_alerts.send_portfolio_alert(total_value, change_percent)

async def send_competition_alert(rank: int, portfolio_value: float, participants: int):
    """Send competition alert"""
    await telegram_alerts.send_competition_alert(rank, portfolio_value, participants)

async def send_rebalancing_alert(orders_count: int, success: bool = True):
    """Send rebalancing alert"""
    await telegram_alerts.send_rebalancing_alert(orders_count, success)

async def send_error_alert(error_message: str, context: str = "Trading System"):
    """Send error alert"""
    await telegram_alerts.send_error_alert(error_message, context)

async def send_startup_alert(bot_name: str = "Gunahkar Casper"):
    """Send startup alert"""
    await telegram_alerts.send_startup_alert(bot_name)

async def send_daily_report(total_pnl: float, trades_count: int, success_rate: float):
    """Send daily report"""
    await telegram_alerts.send_daily_report(total_pnl, trades_count, success_rate)

# Test function
def test_telegram_alerts():
    """Test all Telegram alert functions"""
    print("🧪 Testing Telegram alerts...")
    
    # Test basic message
    telegram_alerts.send_message("🧪 Testing Telegram alerts system...")
    
    # Test trade alert
    send_trade_alert("WETH", "buy", 0.1, 2500.50, True)
    
    # Test portfolio alert
    send_portfolio_alert(15000.75, 2.5)
    
    # Test competition alert
    send_competition_alert(5, 15000.75, 100)
    
    # Test rebalancing alert
    send_rebalancing_alert(3, True)
    
    # Test startup alert
    send_startup_alert("Gunahkar Casper Test")
    
    print("✅ Telegram alerts test completed!")

if __name__ == "__main__":
    test_telegram_alerts()
